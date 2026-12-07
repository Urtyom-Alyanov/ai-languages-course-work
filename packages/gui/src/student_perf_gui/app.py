"""Точка входа настольного приложения (Qt Quick / QML)."""

import sys
from pathlib import Path

from PySide6.QtCore import QUrl
from PySide6.QtGui import QFont
from PySide6.QtQml import QQmlApplicationEngine
from PySide6.QtQuickControls2 import QQuickStyle
from PySide6.QtWidgets import QApplication

from .backend import Backend
from .theme import Theme

QML_DIR = Path(__file__).resolve().parent / "qml"


def main() -> None:
    app = QApplication(sys.argv)

    font = QFont()
    font.setFamilies(["Inter", "Noto Sans", "DejaVu Sans"])
    font.setPixelSize(13)
    app.setFont(font)

    QQuickStyle.setStyle("Basic")

    theme = Theme()
    backend = Backend()

    engine = QQmlApplicationEngine()
    engine.rootContext().setContextProperty("ui", theme)
    engine.rootContext().setContextProperty("backend", backend)
    engine.load(QUrl.fromLocalFile(str(QML_DIR / "Main.qml")))

    if not engine.rootObjects():
        raise SystemExit("Не удалось загрузить QML-интерфейс.")

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
