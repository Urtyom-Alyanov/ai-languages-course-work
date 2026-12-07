import numpy as np
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from matplotlib.figure import Figure
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QApplication,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QTabWidget,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from model_service import (
    category,
    load_bundle,
    load_models,
    load_training_data,
    predict,
    test_predictions,
)


class ChartCanvas(FigureCanvasQTAgg):
    def __init__(self, parent=None, width=5, height=3.6, dpi=100):
        figure = Figure(figsize=(width, height), dpi=dpi)
        super().__init__(figure)
        self.setParent(parent)
        self.figure = figure
        self.axes = figure.add_subplot(111)

    def clear(self):
        self.axes.clear()


class StudentPerformanceApp(QWidget):
    def __init__(self, model, metadata):
        super().__init__()
        self.model = model
        self.metadata = metadata
        self.fields = {}
        self.prediction = None

        self.models, self.metadata = load_models()
        self.data = load_training_data()
        self.test_results = {
            name: test_predictions(current, self.metadata)
            for name, current in self.models.items()
        }

        self.setWindowTitle("Прогноз успеваемости студентов")
        self.setMinimumSize(1100, 720)

        root = QVBoxLayout(self)
        root.setContentsMargins(16, 16, 16, 16)

        title = QLabel("Аналитическое приложение: прогноз среднего балла студента")
        title.setFont(QFont("Segoe UI", 15, QFont.Weight.Bold))
        root.addWidget(title)

        self.tabs = QTabWidget()
        root.addWidget(self.tabs)

        self.forecast_tab = QWidget()
        self.models_tab = QWidget()
        self.features_tab = QWidget()
        self.data_tab = QWidget()
        self.tabs.addTab(self.forecast_tab, "Прогноз")
        self.tabs.addTab(self.models_tab, "Модели")
        self.tabs.addTab(self.features_tab, "Признаки")
        self.tabs.addTab(self.data_tab, "Данные")

        self.build_forecast_tab()
        self.build_models_tab()
        self.build_features_tab()
        self.build_data_tab()
        self.refresh_charts()

    def build_forecast_tab(self):
        layout = QHBoxLayout(self.forecast_tab)

        form_box = QGroupBox("Входные признаки")
        form = QFormLayout(form_box)
        form.setSpacing(8)

        for feature in self.metadata["features"]:
            label = self.metadata["feature_labels"].get(feature, feature)
            low = self.metadata["minimums"][feature]
            high = self.metadata["maximums"][feature]
            field = QLineEdit(str(self.metadata["defaults"][feature]))
            form.addRow(f"{label} ({low:g}–{high:g}):", field)
            self.fields[feature] = field

        buttons = QHBoxLayout()
        predict_button = QPushButton("Спрогнозировать")
        predict_button.clicked.connect(self.on_predict)
        reset_button = QPushButton("Сбросить")
        reset_button.clicked.connect(self.on_reset)
        buttons.addWidget(predict_button)
        buttons.addWidget(reset_button)
        buttons.addStretch()
        form.addRow(buttons)

        layout.addWidget(form_box, 1)

        side = QVBoxLayout()
        self.result = QLabel("Результат появится после нажатия кнопки.")
        self.result.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
        self.result.setWordWrap(True)
        self.result.setAlignment(Qt.AlignmentFlag.AlignTop)
        side.addWidget(self.result)

        self.distribution_canvas = ChartCanvas(width=5.5, height=4)
        side.addWidget(self.distribution_canvas)
        layout.addLayout(side, 1)

    def build_models_tab(self):
        layout = QVBoxLayout(self.models_tab)

        self.metrics_table = QTableWidget(2, 5)
        self.metrics_table.setHorizontalHeaderLabels(
            ["Модель", "MSE", "RMSE", "R²", "Train R²"]
        )
        self.metrics_table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )
        self.fill_metrics_table()
        layout.addWidget(self.metrics_table, 1)

        charts = QHBoxLayout()
        self.linear_canvas = ChartCanvas(width=4.5, height=3.4)
        self.neural_canvas = ChartCanvas(width=4.5, height=3.4)
        charts.addWidget(self.linear_canvas)
        charts.addWidget(self.neural_canvas)
        layout.addLayout(charts, 3)

        self.residual_canvas = ChartCanvas(width=9, height=2.8)
        layout.addWidget(self.residual_canvas, 2)

    def build_features_tab(self):
        layout = QHBoxLayout(self.features_tab)

        self.feature_table = QTableWidget(len(self.metadata["features"]), 4)
        self.feature_table.setHorizontalHeaderLabels(
            ["Признак", "Значение", "Диапазон", "По умолчанию"]
        )
        self.feature_table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )
        self.fill_feature_table()
        layout.addWidget(self.feature_table, 1)

        self.coefficient_canvas = ChartCanvas(width=6, height=4)
        layout.addWidget(self.coefficient_canvas, 1)

    def build_data_tab(self):
        layout = QVBoxLayout(self.data_tab)
        features = self.metadata["features"]
        columns = features + [self.metadata["target"]]
        rows = min(30, len(self.data))

        self.data_table = QTableWidget(rows, len(columns))
        self.data_table.setHorizontalHeaderLabels(
            [self.metadata["feature_labels"].get(c, c) for c in columns]
        )
        self.data_table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )

        for row in range(rows):
            for column, name in enumerate(columns):
                value = self.data.iloc[row][name]
                self.data_table.setItem(row, column, QTableWidgetItem(f"{value:g}"))

        layout.addWidget(self.data_table)

    def fill_metrics_table(self):
        for row, (name, values) in enumerate(self.metadata["metrics"].items()):
            items = [
                name,
                str(values["MSE"]),
                str(values["RMSE"]),
                str(values["R^2"]),
                str(values.get("train_R^2", "-")),
            ]
            for column, text in enumerate(items):
                self.metrics_table.setItem(row, column, QTableWidgetItem(text))

    def fill_feature_table(self, values=None):
        values = values or {}
        for row, feature in enumerate(self.metadata["features"]):
            label = self.metadata["feature_labels"].get(feature, feature)
            low = self.metadata["minimums"][feature]
            high = self.metadata["maximums"][feature]
            default = self.metadata["defaults"][feature]
            current = values.get(feature, default)
            cells = [label, f"{current:g}", f"{low:g}–{high:g}", f"{default:g}"]
            for column, text in enumerate(cells):
                self.feature_table.setItem(row, column, QTableWidgetItem(text))

    def read_values(self):
        values = {}
        for feature, field in self.fields.items():
            raw = field.text().strip().replace(",", ".")
            try:
                value = float(raw)
            except ValueError:
                raise ValueError(f"Некорректное число для признака: {feature}")

            low = self.metadata["minimums"][feature]
            high = self.metadata["maximums"][feature]
            if not low <= value <= high:
                raise ValueError(
                    f"{feature}: значение должно быть от {low:g} до {high:g}"
                )
            values[feature] = value
        return values

    def on_predict(self):
        try:
            values = self.read_values()
            self.prediction = predict(self.model, self.metadata, values)
            self.result.setText(
                f"Прогноз CGPA: {self.prediction:.2f}\n"
                f"Категория: {category(self.prediction)}"
            )
            self.fill_feature_table(values)
            self.refresh_charts()
        except ValueError as error:
            QMessageBox.warning(self, "Ошибка ввода", str(error))

    def on_reset(self):
        for feature, field in self.fields.items():
            field.setText(str(self.metadata["defaults"][feature]))
        self.prediction = None
        self.result.setText("Результат появится после нажатия кнопки.")
        self.fill_feature_table()
        self.refresh_charts()

    def refresh_charts(self):
        self.draw_distribution()
        self.draw_scatter(
            self.linear_canvas,
            "LinearRegression",
            "Линейная регрессия: факт vs прогноз",
        )
        self.draw_scatter(
            self.neural_canvas,
            "MLPRegressor",
            "Нейросеть: факт vs прогноз",
        )
        self.draw_residuals()
        self.draw_coefficients()

    def draw_distribution(self):
        canvas = self.distribution_canvas
        canvas.clear()
        axes = canvas.axes
        axes.hist(
            self.data[self.metadata["target"]],
            bins=[0.5, 1.5, 2.5, 3.5, 4.5, 5.5],
            color="#4f81bd",
            edgecolor="white",
        )
        if self.prediction is not None:
            axes.axvline(self.prediction, color="#c00000", linestyle="--", linewidth=2)
            axes.text(
                self.prediction,
                axes.get_ylim()[1] * 0.9,
                f"прогноз {self.prediction:.2f}",
                color="#c00000",
                ha="center",
            )
        axes.set_title("Распределение CGPA в данных")
        axes.set_xlabel("CGPA")
        axes.set_ylabel("Частота")
        canvas.figure.tight_layout()
        canvas.draw()

    def draw_scatter(self, canvas, model_name, title):
        y_true, y_pred = self.test_results[model_name]
        canvas.clear()
        axes = canvas.axes
        axes.scatter(y_true, y_pred, alpha=0.75, color="#4f81bd")
        axes.plot([1, 5], [1, 5], "r--", linewidth=1.5)
        if self.prediction is not None:
            axes.axhline(self.prediction, color="#7f7f7f", linestyle=":")
        axes.set_xlim(0.5, 5.5)
        axes.set_ylim(0.5, 5.5)
        axes.set_xlabel("Фактический CGPA")
        axes.set_ylabel("Прогноз")
        axes.set_title(title)
        canvas.figure.tight_layout()
        canvas.draw()

    def draw_residuals(self):
        canvas = self.residual_canvas
        canvas.clear()
        axes = canvas.axes
        for name, color in [("LinearRegression", "#4f81bd"), ("MLPRegressor", "#e36c09")]:
            y_true, y_pred = self.test_results[name]
            axes.hist(y_true - y_pred, bins=12, alpha=0.55, label=name, color=color)
        axes.axvline(0, color="black", linewidth=1)
        axes.set_title("Распределение ошибок на тестовой выборке")
        axes.set_xlabel("Факт − прогноз")
        axes.set_ylabel("Частота")
        axes.legend()
        canvas.figure.tight_layout()
        canvas.draw()

    def draw_coefficients(self):
        canvas = self.coefficient_canvas
        canvas.clear()
        axes = canvas.axes
        coefficients = np.abs(self.models["LinearRegression"].named_steps["model"].coef_)
        labels = [
            self.metadata["feature_labels"].get(feature, feature)
            for feature in self.metadata["features"]
        ]
        axes.barh(labels, coefficients, color="#4f81bd")
        axes.invert_yaxis()
        axes.set_title("Вклад признаков в линейную модель")
        axes.set_xlabel("|стандартизованный коэффициент|")
        canvas.figure.tight_layout()
        canvas.draw()


def main():
    model, metadata = load_bundle()
    app = QApplication([])
    window = StudentPerformanceApp(model, metadata)
    window.show()
    app.exec()


if __name__ == "__main__":
    main()
