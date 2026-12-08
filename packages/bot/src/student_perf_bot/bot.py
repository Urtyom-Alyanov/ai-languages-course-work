import asyncio
import os

from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import (
    BotCommand,
    KeyboardButton,
    ReplyKeyboardMarkup,
    ReplyKeyboardRemove,
)
from dotenv import load_dotenv

from student_perf_core.model_service import category, load_bundle, metrics_text, predict
from student_perf_core.olap import AGGREGATIONS, aggregate
from student_perf_core.paths import ROOT

ENV_PATH = ROOT / ".env"
load_dotenv(ENV_PATH)

BOT_TOKEN = os.getenv("BOT_TOKEN")
MODEL, METADATA = load_bundle()
FEATURES = METADATA["features"]

CANCEL_COMMANDS = {"отмена", "cancel", "стоп"}
DEFAULT_COMMANDS = {"по умолчанию", "default", "пропустить"}

KEYBOARD = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="По умолчанию")],
        [KeyboardButton(text="Отмена")],
    ],
    resize_keyboard=True,
)


class ForecastForm(StatesGroup):
    waiting_for_value = State()


dp = Dispatcher(storage=MemoryStorage())


def current_feature(data):
    return FEATURES[data["index"]]


async def ask_next(message, state):
    data = await state.get_data()
    feature = current_feature(data)
    label = METADATA["feature_labels"].get(feature, feature)
    low = METADATA["minimums"][feature]
    high = METADATA["maximums"][feature]
    default = METADATA["defaults"][feature]
    step = data["index"] + 1

    await message.answer(
        f"Шаг {step} из {len(FEATURES)}.\n"
        f"{label} (значения от {low:g} до {high:g}, по умолчанию {default:g}).\n"
        "Введите число или нажмите «По умолчанию».",
        reply_markup=KEYBOARD,
    )


def parse_value(text, feature):
    normalized = text.strip().lower()
    if normalized in DEFAULT_COMMANDS:
        return float(METADATA["defaults"][feature])
    try:
        value = float(text.strip().replace(",", "."))
    except ValueError:
        raise ValueError("Нужно число. Можно ввести «По умолчанию» или «Отмена».")

    low = METADATA["minimums"][feature]
    high = METADATA["maximums"][feature]
    if not low <= value <= high:
        raise ValueError(f"Значение должно быть от {low:g} до {high:g}.")
    return value


@dp.message(CommandStart())
@dp.message(Command("predict"))
async def start_forecast(message, state):
    await state.set_state(ForecastForm.waiting_for_value)
    await state.update_data(index=0, answers={})
    await message.answer(
        "Начнём прогноз среднего балла за последний семестр.\n"
        f"Модель: {METADATA['best_model']}.",
        reply_markup=ReplyKeyboardRemove(),
    )
    await ask_next(message, state)


@dp.message(Command("help"))
async def help_command(message):
    await message.answer(
        "Команды:\n"
        "/start — начать прогноз\n"
        "/metrics — метрики моделей\n"
        "/features — список признаков\n"
        "/olap — OLAP-срез по стипендии\n"
        "/cancel — отменить прогноз\n"
        "/help — эта справка"
    )


@dp.message(Command("metrics"))
async def metrics_command(message):
    await message.answer(metrics_text(METADATA))


@dp.message(Command("features"))
async def features_command(message):
    lines = ["Признаки модели:"]
    for feature in FEATURES:
        lines.append(f"• {METADATA['feature_labels'].get(feature, feature)}")
    await message.answer("\n".join(lines))


@dp.message(Command("olap"))
async def olap_command(message):
    target = "Cumulative grade point average in the last semester (/4.00)"
    cube = aggregate("Scholarship type", target, "mean")
    lines = [
        "OLAP-срез: средний CGPA по типу стипендии",
        "Стипендия | Среднее | Кол-во",
    ]
    counts = aggregate("Scholarship type", target, "count")
    count_by_code = {
        label: value
        for label, value in zip(cube["rowLabels"], counts["chartValues"], strict=True)
    }
    for label, value in zip(cube["rowLabels"], cube["chartValues"], strict=True):
        lines.append(f"{label} | {value:.3f} | {int(count_by_code.get(label, 0))}")
    lines.append("Типы стипендии: 1 — нет, 2 — 25%, 3 — 50%, 4 — 75%, 5 — полная.")
    await message.answer("\n".join(lines))


@dp.message(Command("cancel"))
async def cancel_command(message, state):
    await state.clear()
    await message.answer("Прогноз отменён.", reply_markup=ReplyKeyboardRemove())


@dp.message(ForecastForm.waiting_for_value)
async def handle_value(message, state):
    data = await state.get_data()
    feature = current_feature(data)

    if message.text and message.text.strip().lower() in CANCEL_COMMANDS:
        await state.clear()
        await message.answer("Прогноз отменён.", reply_markup=ReplyKeyboardRemove())
        return

    if not message.text:
        await message.answer("Пришлите числовое значение.")
        return

    try:
        value = parse_value(message.text, feature)
    except ValueError as error:
        await message.answer(str(error))
        return

    answers = data["answers"]
    answers[feature] = value
    index = data["index"] + 1

    if index == len(FEATURES):
        prediction = predict(MODEL, METADATA, answers)
        await state.clear()
        await message.answer(
            f"Прогноз CGPA: {prediction:.2f}\n"
            f"Категория: {category(prediction)}\n\n"
            "Чтобы повторить, отправьте /start.",
            reply_markup=ReplyKeyboardRemove(),
        )
        return

    await state.update_data(index=index, answers=answers)
    await ask_next(message, state)


@dp.message()
async def unknown_message(message):
    await message.answer(
        "Отправьте /start, чтобы начать прогноз, или /help для справки."
    )


async def setup_commands(bot):
    await bot.set_my_commands(
        [
            BotCommand(command="start", description="Начать прогноз"),
            BotCommand(command="predict", description="Начать прогноз"),
            BotCommand(command="metrics", description="Метрики моделей"),
            BotCommand(command="features", description="Список признаков"),
            BotCommand(command="olap", description="OLAP-срез по стипендии"),
            BotCommand(command="cancel", description="Отменить прогноз"),
            BotCommand(command="help", description="Справка"),
        ]
    )


async def run() -> None:
    if not BOT_TOKEN:
        raise SystemExit("Заполните BOT_TOKEN в файле .env в корне проекта.")

    bot = Bot(token=BOT_TOKEN)
    await setup_commands(bot)
    await dp.start_polling(bot)


def main() -> None:
    asyncio.run(run())


if __name__ == "__main__":
    main()
