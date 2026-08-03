from __future__ import annotations

from PySide6.QtCore import QObject, QTimer, Signal


class QuestionTimer(QObject):
    """문항별 제한시간을 별도 기능으로 관리한다."""

    tick = Signal(int)
    timeout = Signal()

    def __init__(self, limit_seconds: int, parent=None):
        super().__init__(parent)
        self.limit_seconds = limit_seconds
        self.remaining_seconds = limit_seconds

        self.timer = QTimer(self)
        self.timer.setInterval(1000)
        self.timer.timeout.connect(self._on_tick)

    def start(self) -> None:
        self.stop()
        self.remaining_seconds = self.limit_seconds
        self.tick.emit(self.remaining_seconds)
        self.timer.start()

    def stop(self) -> None:
        if self.timer.isActive():
            self.timer.stop()

    def _on_tick(self) -> None:
        self.remaining_seconds -= 1
        self.tick.emit(self.remaining_seconds)

        if self.remaining_seconds <= 0:
            self.stop()
            self.timeout.emit()

    def elapsed_seconds(self) -> int:
        return self.limit_seconds - self.remaining_seconds
