"""Мост между Python-моделями и QML-интерфейсом."""

from __future__ import annotations

from typing import TypedDict

import numpy as np
from PySide6.QtCore import Property, QObject, Signal, Slot

from student_perf_core.model_service import (
    category,
    load_bundle,
    load_models,
    load_training_data,
    predict,
    test_predictions,
)
from student_perf_core.olap import (
    AGGREGATIONS,
    aggregate,
    available_dimensions,
    available_measures,
)

MODEL_TITLES = {
    "LinearRegression": "Линейная регрессия",
    "MLPRegressor": "Нейросеть",
    "RandomForestRegressor": "Случайный лес",
    "GradientBoostingRegressor": "Градиентный бустинг",
}

SHORT_LABELS = {
    "Sex": "Пол",
    "Scholarship type": "Стипендия",
    "Discussion improves my interest and success in the course": "Обсуждения",
    "Expected Cumulative grade point average in the graduation (/4.00)": "Ожидаемый CGPA",
}

DISTRIBUTION_BINS = [0.5, 1.5, 2.5, 3.5, 4.5, 5.5]
RESIDUAL_BINS = 12
DATA_PREVIEW_ROWS = 30


class Distribution(TypedDict):
    labels: list[str]
    counts: list[int]
    max: int


class ResidualSeries(TypedDict):
    name: str
    title: str
    counts: list[int]


class Residuals(TypedDict):
    labels: list[str]
    series: list[ResidualSeries]
    max: int


def characteristic_index(value: float) -> int:
    if value < 2:
        return 0
    if value < 2.5:
        return 1
    if value < 3:
        return 2
    if value < 3.5:
        return 3
    return 4


class Backend(QObject):
    dataChanged = Signal()
    importanceChanged = Signal()
    predictionChanged = Signal()

    olapChanged = Signal()

    def __init__(self, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self._model, self._metadata = load_bundle()
        self._models, _ = load_models()
        self._data = load_training_data()

        features = self._metadata["features"]
        self._values = {
            name: float(self._metadata["defaults"][name]) for name in features
        }
        self._prediction: float | None = None

        self._importance_names = [
            name
            for name, model in self._models.items()
            if hasattr(model.named_steps["model"], "coef_")
            or hasattr(model.named_steps["model"], "feature_importances_")
        ]
        self._importance_index = 0

        self._test = {
            name: test_predictions(model, self._metadata)
            for name, model in self._models.items()
        }
        self._distribution: Distribution = self._build_distribution()
        self._residuals: Residuals = self._build_residuals()

        self._olap_dimensions = available_dimensions(self._data)
        self._olap_measures = available_measures(self._data)
        self._olap_aggs = list(AGGREGATIONS.keys())
        self._olap_row = "Scholarship type" if "Scholarship type" in self._olap_dimensions else self._olap_dimensions[0]
        self._olap_col = ""  # no column dimension by default
        self._olap_measure = (
            "Cumulative grade point average in the last semester (/4.00)"
            if "Cumulative grade point average in the last semester (/4.00)" in self._olap_measures
            else self._olap_measures[0]
        )
        self._olap_agg = "mean"
        self._olap_result = self._rebuild_olap()

    # --- входные признаки -------------------------------------------------

    @Property(list, notify=dataChanged)
    def features(self) -> list[dict[str, object]]:
        result = []
        for name in self._metadata["features"]:
            low = float(self._metadata["minimums"][name])
            high = float(self._metadata["maximums"][name])
            step = 1.0 if high - low <= 10 else 0.1
            result.append(
                {
                    "name": name,
                    "title": self._metadata["feature_labels"].get(name, name),
                    "minimum": low,
                    "maximum": high,
                    "default": float(self._metadata["defaults"][name]),
                    "step": step,
                    "decimals": 0 if step == 1.0 else 1,
                }
            )
        return result

    @Slot(str, result=float)
    def valueFor(self, name: str) -> float:
        return self._values.get(name, 0.0)

    @Slot(str, float)
    def setValue(self, name: str, value: float) -> None:
        if name in self._values:
            self._values[name] = float(value)

    # --- прогноз ----------------------------------------------------------

    @Property(bool, notify=predictionChanged)
    def hasPrediction(self) -> bool:
        return self._prediction is not None

    @Property(dict, notify=predictionChanged)
    def prediction(self) -> dict[str, object]:
        if self._prediction is None:
            return {}
        value = float(self._prediction)
        return {
            "value": round(value, 2),
            "category": category(value),
            "categoryIndex": characteristic_index(value),
        }

    @Slot()
    def predict(self) -> None:
        self._prediction = predict(self._model, self._metadata, self._values)
        self.predictionChanged.emit()

    @Slot()
    def reset(self) -> None:
        self._values = {
            name: float(self._metadata["defaults"][name])
            for name in self._metadata["features"]
        }
        self._prediction = None
        self.dataChanged.emit()
        self.predictionChanged.emit()

    # --- модели -----------------------------------------------------------

    @Property(str, notify=dataChanged)
    def bestModelTitle(self) -> str:
        name = self._metadata["best_model"]
        return MODEL_TITLES.get(name, name)

    @Property(list, notify=dataChanged)
    def metrics(self) -> list[dict[str, object]]:
        best = self._metadata["best_model"]
        result = []
        for name, values in self._metadata["metrics"].items():
            result.append(
                {
                    "name": name,
                    "title": MODEL_TITLES.get(name, name),
                    "mse": float(values["MSE"]),
                    "rmse": float(values["RMSE"]),
                    "r2": float(values["R^2"]),
                    "trainR2": float(values.get("train_R^2", 0.0)),
                    "isBest": name == best,
                }
            )
        return result

    @Property(list, notify=dataChanged)
    def scatter(self) -> list[dict[str, object]]:
        result = []
        for name, (y_true, y_pred) in self._test.items():
            points = [
                {"x": float(actual), "y": float(estimated)}
                for actual, estimated in zip(y_true, y_pred, strict=True)
            ]
            result.append(
                {
                    "name": name,
                    "title": MODEL_TITLES.get(name, name),
                    "points": points,
                }
            )
        return result

    # --- графики ----------------------------------------------------------

    def _build_distribution(self) -> Distribution:
        target = self._metadata["target"]
        counts, _ = np.histogram(
            self._data[target].astype(float), bins=DISTRIBUTION_BINS
        )
        labels = [
            f"{low:g}–{high:g}"
            for low, high in zip(
                DISTRIBUTION_BINS[:-1], DISTRIBUTION_BINS[1:], strict=True
            )
        ]
        return {
            "labels": labels,
            "counts": [int(value) for value in counts],
            "max": int(counts.max()) + 1,
        }

    def _build_residuals(self) -> Residuals:
        errors = {
            name: np.asarray(y_true) - np.asarray(y_pred)
            for name, (y_true, y_pred) in self._test.items()
        }
        edges = np.histogram_bin_edges(
            np.concatenate(list(errors.values())), bins=RESIDUAL_BINS
        )
        centers = (edges[:-1] + edges[1:]) / 2
        series: list[ResidualSeries] = []
        peak = 0
        for name, values in errors.items():
            counts, _ = np.histogram(values, bins=edges)
            peak = max(peak, int(counts.max()))
            series.append(
                {
                    "name": name,
                    "title": MODEL_TITLES.get(name, name),
                    "counts": [int(value) for value in counts],
                }
            )
        return {
            "labels": [f"{center:.1f}" for center in centers],
            "series": series,
            "max": peak + 1,
        }

    @Property(list, notify=dataChanged)
    def distributionLabels(self) -> list[str]:
        return self._distribution["labels"]

    @Property(list, notify=dataChanged)
    def distributionCounts(self) -> list[int]:
        return self._distribution["counts"]

    @Property(int, notify=dataChanged)
    def distributionMax(self) -> int:
        return self._distribution["max"]

    @Property(list, notify=dataChanged)
    def residualLabels(self) -> list[str]:
        return self._residuals["labels"]

    @Property(list, notify=dataChanged)
    def residualSeries(self) -> list[ResidualSeries]:
        return self._residuals["series"]

    @Property(int, notify=dataChanged)
    def residualMax(self) -> int:
        return self._residuals["max"]

    # --- важность признаков ----------------------------------------------

    @Property(list, notify=dataChanged)
    def importanceOptions(self) -> list[dict[str, str]]:
        return [
            {"name": name, "title": MODEL_TITLES.get(name, name)}
            for name in self._importance_names
        ]

    @Property(int, notify=importanceChanged)
    def importanceIndex(self) -> int:
        return self._importance_index

    @Slot(int)
    def setImportanceIndex(self, index: int) -> None:
        if 0 <= index < len(self._importance_names) and index != self._importance_index:
            self._importance_index = index
            self.importanceChanged.emit()

    def _importance_model(self):
        name = self._importance_names[self._importance_index]
        return name, self._models[name]

    @Property(str, notify=importanceChanged)
    def importanceCaption(self) -> str:
        name, model = self._importance_model()
        step = model.named_steps["model"]
        metric = "|коэффициент|" if hasattr(step, "coef_") else "важность признака"
        return f"{MODEL_TITLES.get(name, name)} · {metric}"

    @Property(list, notify=importanceChanged)
    def importanceLabels(self) -> list[str]:
        labels = []
        for feature in reversed(self._metadata["features"]):
            labels.append(
                SHORT_LABELS.get(feature)
                or self._metadata["feature_labels"].get(feature, feature)
            )
        return labels

    def _importance_values(self) -> list[float]:
        _, model = self._importance_model()
        step = model.named_steps["model"]
        if hasattr(step, "coef_"):
            values = [abs(float(value)) for value in step.coef_]
        else:
            values = [float(value) for value in step.feature_importances_]
        return list(reversed(values))

    @Property(list, notify=importanceChanged)
    def importanceValues(self) -> list[float]:
        return self._importance_values()

    @Property(float, notify=importanceChanged)
    def importanceMax(self) -> float:
        values = self._importance_values()
        return max(values) * 1.15 if values else 1.0

    # --- таблица данных ---------------------------------------------------

    @Property(list, notify=dataChanged)
    def dataColumns(self) -> list[str]:
        target = self._metadata["target"]
        labels = [
            SHORT_LABELS.get(feature)
            or self._metadata["feature_labels"].get(feature, feature)
            for feature in self._metadata["features"]
        ]
        labels.append("CGPA" if target else "Цель")
        return labels

    @Property(list, notify=dataChanged)
    def dataRows(self) -> list[list[str]]:
        columns = list(self._metadata["features"]) + [self._metadata["target"]]
        preview = self._data.head(DATA_PREVIEW_ROWS)
        return [
            [f"{float(value):g}" for value in row]
            for row in preview[columns].itertuples(index=False, name=None)
        ]

    @Property(int, notify=dataChanged)
    def dataTotal(self) -> int:
        return len(self._data)

    # --- OLAP -------------------------------------------------------------

    def _rebuild_olap(self) -> dict:
        col = self._olap_col or None
        return aggregate(
            row_dim=self._olap_row,
            col_dim=col,
            measure=self._olap_measure,
            agg=self._olap_agg,
            data=self._data,
        )

    def _refresh_olap(self) -> None:
        self._olap_result = self._rebuild_olap()
        self.olapChanged.emit()

    @Property(list, notify=dataChanged)
    def olapDimensions(self) -> list[str]:
        return self._olap_dimensions

    @Property(list, notify=dataChanged)
    def olapMeasures(self) -> list[str]:
        return self._olap_measures

    @Property(list, notify=dataChanged)
    def olapAggs(self) -> list[dict[str, str]]:
        return [{"name": k, "title": v} for k, v in AGGREGATIONS.items()]

    @Property(str, notify=olapChanged)
    def olapRowDim(self) -> str:
        return self._olap_row

    @Slot(str)
    def setOlapRowDim(self, name: str) -> None:
        if name in self._olap_dimensions and name != self._olap_row:
            self._olap_row = name
            if self._olap_col == self._olap_row:
                self._olap_col = ""
            self._refresh_olap()

    @Property(str, notify=olapChanged)
    def olapColDim(self) -> str:
        return self._olap_col

    @Slot(str)
    def setOlapColDim(self, name: str) -> None:
        # empty string means "no column dimension"
        if name == self._olap_row:
            name = ""
        if name != self._olap_col and (name == "" or name in self._olap_dimensions):
            self._olap_col = name
            self._refresh_olap()

    @Property(str, notify=olapChanged)
    def olapMeasure(self) -> str:
        return self._olap_measure

    @Slot(str)
    def setOlapMeasure(self, name: str) -> None:
        if name in self._olap_measures and name != self._olap_measure:
            self._olap_measure = name
            self._refresh_olap()

    @Property(str, notify=olapChanged)
    def olapAgg(self) -> str:
        return self._olap_agg

    @Slot(str)
    def setOlapAgg(self, name: str) -> None:
        if name in self._olap_aggs and name != self._olap_agg:
            self._olap_agg = name
            self._refresh_olap()

    @Property(dict, notify=olapChanged)
    def olap(self) -> dict:
        return self._olap_result
