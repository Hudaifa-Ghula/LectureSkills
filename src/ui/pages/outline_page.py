from __future__ import annotations

from typing import Callable

from PySide6.QtWidgets import QLabel, QPushButton, QVBoxLayout, QWidget
import qtawesome as qta

from src.ui.widgets.outline_editor import OutlineEditor


class OutlinePage(QWidget):
    def __init__(self, on_generate: Callable[[], None], on_accept: Callable[[], None]) -> None:
        super().__init__()
        self.on_generate = on_generate
        self.on_accept = on_accept
        self.editor = OutlineEditor()
        self.status_label = QLabel("Ready.")

        heading = QLabel("Outline")
        heading.setProperty("heading", True)
        self.generate_button = QPushButton(" Generate Outline")
        self.generate_button.setIcon(qta.icon("fa5s.magic", color="white"))
        self.generate_button.clicked.connect(self.on_generate)
        
        self.accept_button = QPushButton(" Accept & Continue")
        self.accept_button.setIcon(qta.icon("fa5s.check", color="white"))
        self.accept_button.clicked.connect(self.on_accept)

        layout = QVBoxLayout(self)
        layout.addWidget(heading)
        layout.addWidget(self.generate_button)
        layout.addWidget(self.status_label)
        layout.addWidget(self.editor, 1)
        layout.addWidget(self.accept_button)

    def set_running(self, running: bool, status: str) -> None:
        self.generate_button.setEnabled(not running)
        self.accept_button.setEnabled(not running)
        self.status_label.setText(status)
