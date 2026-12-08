# Перечень и описание файлов архива

Курсовая работа: «Прогнозирование успеваемости студентов» (Python, ИИ).

## Структура

| Путь | Описание |
|---|---|
| `README.md` | Краткое описание проекта, команды запуска. |
| `pyproject.toml`, `uv.lock`, `.python-version` | Конфигурация uv-workspace, зафиксированные зависимости. |
| `.env.example` | Пример переменных окружения (BOT_TOKEN для Telegram-бота). |
| `docs/Пояснительная_записка.docx` | Пояснительная записка по курсовой работе. |
| `docs/Прогнозирование успеваемости студентов.pptx` | Презентация к защите. |
| `docs/ЯП_Пояснение к структуре 2026.pdf` | Методические указания/структура работы. |
| `docs/ARCHIVE_MANIFEST.md` | Настоящий перечень файлов архива. |
| `preparing.ipynb` | Ноутбук EDA/подготовки данных, статистики, корреляции, OLAP-срез, обучение моделей. |

### Данные (`data/`)

| Путь | Описание |
|---|---|
| `data/raw/StudentsPerformance_with_headers.csv` | Исходный датасет UCI № 856. |
| `data/raw/StudentsPerformance_with_headers_cleared.csv` | Очищенный датасет (31 признак). |
| `data/raw/StudentsPerformance_with_headers_encoded.csv` | Датасет после one-hot кодирования номинальных признаков. |
| `data/raw/StudentsPerformance_with_headers_description.txt` | Описание полей исходного датасета. |
| `data/raw/numeric_stats.csv` | Количественные статистики признаков. |
| `data/raw/categorical_stats.csv` | Частотные статистики категориальных признаков. |
| `data/models/*.joblib` | Сохранённые обученные модели и `metadata.joblib` (создаются `student-perf-train`). |

### Код (uv-workspace, `packages/`)

| Путь | Описание |
|---|---|
| `packages/core/src/student_perf_core/train.py` | Обучение 4 моделей, выбор лучшей, сохранение артефактов. |
| `packages/core/src/student_perf_core/model_service.py` | Загрузка моделей/данных, прогноз, категории, метрики. |
| `packages/core/src/student_perf_core/olap.py` | OLAP-агрегации (срезы/куб): измерения, меры, mean/count/min/max, pivot. |
| `packages/core/src/student_perf_core/paths.py` | Пути к корню проекта и данным. |
| `packages/gui/src/student_perf_gui/app.py` | Точка входа Qt/QML приложения. |
| `packages/gui/src/student_perf_gui/backend.py` | QML-backend: прогноз, метрики, графики, OLAP. |
| `packages/gui/src/student_perf_gui/theme.py` | Тема (светлая/тёмная). |
| `packages/gui/src/student_perf_gui/qml/Main.qml` | Главное окно и навигация. |
| `packages/gui/src/student_perf_gui/qml/pages/ForecastPage.qml` | Страница прогноза. |
| `packages/gui/src/student_perf_gui/qml/pages/ModelsPage.qml` | Метрики и графики качества. |
| `packages/gui/src/student_perf_gui/qml/pages/OlapPage.qml` | OLAP-срез/куб (таблица + диаграмма). |
| `packages/gui/src/student_perf_gui/qml/pages/FeaturesPage.qml` | Признаки и важность. |
| `packages/gui/src/student_perf_gui/qml/pages/DataPage.qml` | Просмотр данных. |
| `packages/gui/src/student_perf_gui/qml/components/*.qml` | Переиспользуемые UI-компоненты. |
| `packages/bot/src/student_perf_bot/bot.py` | Telegram-бот (aiogram): /start, /predict, /metrics, /features, /olap, /cancel, /help. |

### Предыдущая курсовая (Loginom)

| Путь | Описание |
|---|---|
| `loginom/main.lgp` | Сценарий Loginom; содержит узел «Куб» (TBGCubeView) — исходный OLAP-анализ. |
| `loginom/DS_kursovaya_text_Klochkov_A_V_PIN2516.docx` | Текст прошлой курсовой (Loginom). |
| `loginom/DS_kursovaya_presentation_KlochkovArtem.pptx` | Презентация прошлой курсовой. |
| `loginom/DS_project_first_step_Klochkov_A_V_PIN2516.docx` | Первый этап/задание прошлой работы. |
| `loginom/StudentsPerformance_with_headers*.csv` | Данные, использованные в Loginom-сценарии. |
| `loginom/libs/python_kits/*.lgp` | Библиотеки/наборы Loginom (внешние компоненты). |

## Команды

```bash
uv sync
uv run student-perf-train
uv run student-perf-gui
uv run student-perf-bot
```
