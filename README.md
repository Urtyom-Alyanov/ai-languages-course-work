## Прогнозирование успеваемости студентов

Данный репозиторий относится к курсовой работе по дисциплине "Языки программирования для задач искусственного интелекта".
**Тема**: Разработка приложения на языке программирования Python для прогнозирования успеваемости студентов.

### Структура

Репозиторий организован как uv-workspace (аналог Cargo workspace) из трёх пакетов с общим `uv.lock` и `.venv`:

- `packages/core/` — `student-perf-core`: загрузка данных, обучение моделей и прогноз (общий код).
- `packages/gui/` — `student-perf-gui`: настольное приложение на PySide6 + QML (Qt Quick).
- `packages/bot/` — `student-perf-bot`: Telegram-бот на aiogram.

Данные и артефакты:

- `data/raw/` — датасет UCI и производные CSV.
- `data/models/` — обученные модели (`*.joblib`, в git не хранятся).
- `preparing.ipynb` — EDA и подготовка данных.
- `loginom/` — прошлая курсовая работа (отчёт и связанные файлы), выполненная в программе Loginom CE.
- `docs/` — связанная с проектом документация: пояснительная записка, презентация, ТЗ.

### Окружение

Нужен [uv](https://docs.astral.sh/uv/); Python 3.13 uv поставит сам по `.python-version`.

```bash
uv sync                      # единое окружение для всех пакетов
cp .env.example .env         # BOT_TOKEN для телеграм-бота
uv run student-perf-train    # создаёт data/models/*.joblib
uv run student-perf-gui      # настольное приложение
uv run student-perf-bot      # телеграм-бот
```

Ноутбук: `uv run jupyter lab preparing.ipynb`.

Зависимости каждого пакета описаны в его `pyproject.toml`, общие версии фиксирует `uv.lock`.
Обновление зависимостей: `uv lock --upgrade && uv sync`.

### Лицензия

Датасет распространяется под лицензией CC-BY 4.0 - [Источник](https://archive.ics.uci.edu/dataset/856/higher+education+students+performance+evaluation)
Программное обеспечение, что работает с данным датасетом - [MIT](./LICENSE)
