"""Обучение моделей прогноза успеваемости и сохранение артефактов.

Использует очищенный датасет из data/raw и пишет модели в data/models.
Корреляционный отбор признаков, затем сравнение нескольких регрессоров:
линейная регрессия, нейросеть, случайный лес и градиентный бустинг.
"""

from pathlib import Path
from typing import TypedDict

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.neural_network import MLPRegressor
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from .paths import MODELS_DIR, RAW_DIR

DATA_FILE = RAW_DIR / "StudentsPerformance_with_headers_cleared.csv"
TARGET = "Cumulative grade point average in the last semester (/4.00)"
GRADE_COLUMN = "GRADE"
FEATURE_THRESHOLD = 0.2
RANDOM_STATE = 42

FEATURE_LABELS = {
    "Expected Cumulative grade point average in the graduation (/4.00)": (
        "Ожидаемый средний балл при выпуске (1–5)"
    ),
    "Sex": "Пол (1 — female, 2 — male)",
    "Scholarship type": "Стипендия (1 — нет, 5 — полная)",
    "Discussion improves my interest and success in the course": (
        "Обсуждения на занятиях (1 — никогда, 3 — всегда)"
    ),
}

MODEL_FILES = {
    "LinearRegression": "linear_regression.joblib",
    "MLPRegressor": "neural_network_regression.joblib",
    "RandomForestRegressor": "random_forest_regression.joblib",
    "GradientBoostingRegressor": "gradient_boosting_regression.joblib",
}


class Metadata(TypedDict):
    target: str
    features: list[str]
    feature_labels: dict[str, str]
    best_model: str
    model_files: dict[str, str]
    metrics: dict[str, dict[str, float]]
    defaults: dict[str, float]
    minimums: dict[str, float]
    maximums: dict[str, float]


def load_data() -> pd.DataFrame:
    if not DATA_FILE.is_file():
        raise SystemExit(
            f"Нет файла {DATA_FILE.relative_to(DATA_FILE.parents[2])}. "
            "Он создаётся в preparing.ipynb."
        )
    return pd.read_csv(DATA_FILE)


def select_features(data: pd.DataFrame) -> list[str]:
    correlations = data.corr(numeric_only=True)[TARGET].drop([TARGET, GRADE_COLUMN])
    return correlations[correlations.abs() >= FEATURE_THRESHOLD].index.tolist()


def build_models() -> dict[str, Pipeline]:
    return {
        "LinearRegression": Pipeline(
            [
                ("scaler", StandardScaler()),
                ("model", LinearRegression()),
            ]
        ),
        "MLPRegressor": Pipeline(
            [
                ("scaler", StandardScaler()),
                (
                    "model",
                    MLPRegressor(
                        hidden_layer_sizes=(52, 26),
                        max_iter=3000,
                        random_state=RANDOM_STATE,
                        early_stopping=True,
                        validation_fraction=0.2,
                        n_iter_no_change=50,
                    ),
                ),
            ]
        ),
        "RandomForestRegressor": Pipeline(
            [
                ("scaler", StandardScaler()),
                (
                    "model",
                    RandomForestRegressor(
                        n_estimators=300,
                        min_samples_leaf=3,
                        random_state=RANDOM_STATE,
                        n_jobs=-1,
                    ),
                ),
            ]
        ),
        "GradientBoostingRegressor": Pipeline(
            [
                ("scaler", StandardScaler()),
                (
                    "model",
                    GradientBoostingRegressor(
                        n_estimators=300,
                        learning_rate=0.05,
                        max_depth=3,
                        random_state=RANDOM_STATE,
                    ),
                ),
            ]
        ),
    }


def quality(y_true: pd.Series, y_pred: np.ndarray) -> dict[str, float]:
    mse = mean_squared_error(y_true, y_pred)
    return {
        "MSE": round(float(mse), 4),
        "RMSE": round(float(np.sqrt(mse)), 4),
        "R^2": round(float(r2_score(y_true, y_pred)), 4),
    }


def train_models(
    data: pd.DataFrame, features: list[str]
) -> tuple[dict[str, Pipeline], pd.DataFrame]:
    X = data[features].astype(float)
    y = data[TARGET].astype(float)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.3, random_state=RANDOM_STATE
    )

    models = build_models()
    rows = []
    for name, model in models.items():
        model.fit(X_train, y_train)
        rows.append(
            {
                "model": name,
                **quality(y_test, model.predict(X_test)),
                "train_R^2": round(float(model.score(X_train, y_train)), 4),
            }
        )
    return models, pd.DataFrame(rows).set_index("model")


def build_metadata(
    data: pd.DataFrame, features: list[str], results: pd.DataFrame
) -> Metadata:
    best_name = str(results["R^2"].idxmax())
    return {
        "target": TARGET,
        "features": features,
        "feature_labels": {c: FEATURE_LABELS.get(c, c) for c in features},
        "best_model": best_name,
        "model_files": MODEL_FILES,
        "metrics": results.to_dict("index"),
        "defaults": {c: float(data[c].median()) for c in features},
        "minimums": {c: float(data[c].min()) for c in features},
        "maximums": {c: float(data[c].max()) for c in features},
    }


def main() -> None:
    data = load_data()
    features = select_features(data)
    models, results = train_models(data, features)
    metadata = build_metadata(data, features, results)

    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    for name, model in models.items():
        joblib.dump(model, MODELS_DIR / MODEL_FILES[name])
    joblib.dump(
        models[metadata["best_model"]], MODELS_DIR / "student_performance_model.joblib"
    )
    joblib.dump(metadata, MODELS_DIR / "metadata.joblib")

    print(f"Признаки ({len(features)}): {features}")
    print(results)
    print(f"Лучшая модель: {metadata['best_model']}")
    print(f"Сохранено в {MODELS_DIR}: " + ", ".join(MODEL_FILES.values()))


if __name__ == "__main__":
    main()
