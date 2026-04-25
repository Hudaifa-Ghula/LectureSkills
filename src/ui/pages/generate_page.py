from __future__ import annotations

from typing import Callable

from PySide6.QtWidgets import QLabel, QPushButton, QProgressBar, QTextEdit, QVBoxLayout, QWidget
import qtawesome as qta


class GeneratePage(QWidget):
    def __init__(self, on_generate: Callable[[], None]) -> None:
        super().__init__()
        self.on_generate = on_generate
        self.progress = QProgressBar()
        self.progress.setRange(0, 100)
        self.status_label = QLabel("Ready.")
        self.log = QTextEdit()
        self.log.setReadOnly(True)

        heading = QLabel("Generate Lecture")
        heading.setProperty("heading", True)
        self.generate_button = QPushButton(" Generate Lecture")
        self.generate_button.setIcon(qta.icon("fa5s.bolt", color="white"))
        self.generate_button.clicked.connect(self.on_generate)

        layout = QVBoxLayout(self)
        layout.addWidget(heading)
        layout.addWidget(self.generate_button)
        layout.addWidget(self.progress)
        layout.addWidget(self.status_label)
        layout.addWidget(self.log, 1)

    def append_log(self, text: str) -> None:
        self.log.append(text)

    def set_status(self, text: str, value: int | None = None) -> None:
        self.status_label.setText(text)
        if value is not None:
            self.progress.setValue(value)

    def set_running(self, running: bool) -> None:
        self.generate_button.setEnabled(not running)
