"""Пути к данным проекта.

Корень определяется по файлу uv.lock, чтобы пути не зависели от текущего
каталога и от глубины вложенности пакета.
"""

from pathlib import Path


def find_project_root(start: Path | None = None) -> Path:
    current = (start or Path(__file__)).resolve()
    for parent in (current, *current.parents):
        if (parent / "uv.lock").is_file():
            return parent
    raise RuntimeError("Не найден корень проекта: нет файла uv.lock.")


ROOT = find_project_root()
DATA_DIR = ROOT / "data"
RAW_DIR = DATA_DIR / "raw"
MODELS_DIR = DATA_DIR / "models"
