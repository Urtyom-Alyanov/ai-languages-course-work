from pathlib import Path

import joblib
import pandas as pd
from sklearn.model_selection import train_test_split

BASE_DIR = Path(__file__).resolve().parent
MODELS_DIR = BASE_DIR / "models"


def load_bundle():
    metadata = joblib.load(MODELS_DIR / "metadata.joblib")
    model = joblib.load(MODELS_DIR / "student_performance_model.joblib")
    return model, metadata


def load_models():
    metadata = joblib.load(MODELS_DIR / "metadata.joblib")
    return {
        "LinearRegression": joblib.load(MODELS_DIR / "linear_regression.joblib"),
        "MLPRegressor": joblib.load(MODELS_DIR / "neural_network_regression.joblib"),
    }, metadata


def load_training_data():
    return pd.read_csv(BASE_DIR / "StudentsPerformance_with_headers_cleared.csv")


def test_predictions(model, metadata):
    data = load_training_data()
    X = data[metadata["features"]]
    y = data[metadata["target"]]
    _, X_test, _, y_test = train_test_split(
        X, y, test_size=0.3, random_state=42
    )
    return y_test.to_numpy(), model.predict(X_test)


def predict(model, metadata, values):
    features = metadata["features"]
    row = pd.DataFrame([[float(values[name]) for name in features]], columns=features)
    return float(model.predict(row)[0])


def category(value):
    if value < 2:
        return "1: ниже 2.00"
    if value < 2.5:
        return "2: 2.00–2.49"
    if value < 3:
        return "3: 2.50–2.99"
    if value < 3.5:
        return "4: 3.00–3.49"
    return "5: выше 3.49"


def metrics_text(metadata):
    lines = ["Метрики на тестовой выборке (70/30):"]
    for name, values in metadata["metrics"].items():
        lines.append(
            f"  {name}: MSE={values['MSE']}, RMSE={values['RMSE']}, R²={values['R^2']}"
        )
    lines.append(f"Используемая модель: {metadata['best_model']}")
    return "\n".join(lines)
