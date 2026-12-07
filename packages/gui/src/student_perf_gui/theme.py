"""Палитра приложения для QML (тёмная и светлая темы)."""

from PySide6.QtCore import Property, QObject, Signal


class Theme(QObject):
    changed = Signal()

    def __init__(self, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self._dark = True

    @Property(bool, notify=changed)
    def dark(self) -> bool:
        return self._dark

    @dark.setter
    def dark(self, value: bool) -> None:
        value = bool(value)
        if value != self._dark:
            self._dark = value
            self.changed.emit()

    @Property(str, notify=changed)
    def bg(self) -> str:
        return "#0b1220" if self._dark else "#eef3f8"

    @Property(str, notify=changed)
    def surface(self) -> str:
        return "#111c2e" if self._dark else "#ffffff"

    @Property(str, notify=changed)
    def surfaceAlt(self) -> str:
        return "#182538" if self._dark else "#f4f8fc"

    @Property(str, notify=changed)
    def border(self) -> str:
        return "#243248" if self._dark else "#dbe4ee"

    @Property(str, notify=changed)
    def grid(self) -> str:
        return "#1f2d42" if self._dark else "#e6edf5"

    @Property(str, notify=changed)
    def text(self) -> str:
        return "#e8eef8" if self._dark else "#0f1b2d"

    @Property(str, notify=changed)
    def muted(self) -> str:
        return "#93a4bb" if self._dark else "#5b6b80"

    @Property(str, notify=changed)
    def accent(self) -> str:
        return "#38bdf8" if self._dark else "#0284c7"

    @Property(str, notify=changed)
    def accent2(self) -> str:
        return "#818cf8" if self._dark else "#7c3aed"

    @Property(str, notify=changed)
    def accentSoft(self) -> str:
        return "rgba(56, 189, 248, 0.14)" if self._dark else "rgba(2, 132, 199, 0.10)"

    @Property(str, notify=changed)
    def success(self) -> str:
        return "#34d399" if self._dark else "#059669"

    @Property(str, notify=changed)
    def warning(self) -> str:
        return "#fbbf24" if self._dark else "#b45309"

    @Property(str, notify=changed)
    def danger(self) -> str:
        return "#f87171" if self._dark else "#dc2626"

    @Property(list, notify=changed)
    def chartColors(self) -> list[str]:
        if self._dark:
            return ["#38bdf8", "#a78bfa", "#34d399", "#fbbf24", "#fb7185"]
        return ["#0284c7", "#7c3aed", "#059669", "#d97706", "#db2777"]
