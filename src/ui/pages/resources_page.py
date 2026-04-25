from __future__ import annotations

from typing import Callable

from PySide6.QtWidgets import QFileDialog, QLabel, QPushButton, QVBoxLayout, QWidget
import qtawesome as qta

from src.ui.widgets.resource_list import ResourceList


class ResourcesPage(QWidget):
    def __init__(self, on_process: Callable[[], None]) -> None:
        super().__init__()
        self.on_process = on_process
        self.resource_list = ResourceList()
        self.status_label = QLabel("No resources selected.")

        heading = QLabel("Resources")
        heading.setProperty("heading", True)

        self.add_button = QPushButton(" Add Files")
        self.add_button.setIcon(qta.icon("fa5s.plus", color="white"))
        self.add_button.clicked.connect(self._add_files)
        
        self.process_button = QPushButton(" Process Resources")
        self.process_button.setIcon(qta.icon("fa5s.cogs", color="white"))
        self.process_button.clicked.connect(self.on_process)

        subheading = QLabel("Add PDF, TXT, or Markdown files for lecture generation.")
        subheading.setProperty("subheading", True)

        layout = QVBoxLayout(self)
        layout.addWidget(heading)
        layout.addWidget(subheading)
        layout.addWidget(self.add_button)
        layout.addWidget(self.resource_list, 1)
        layout.addWidget(self.process_button)
        layout.addWidget(self.status_label)

    def _add_files(self) -> None:
        files, _ = QFileDialog.getOpenFileNames(
            self,
            "Select Resources",
            "",
            "Documents (*.pdf *.txt *.md);;All Files (*.*)",
        )
        for file_path in files:
            self.resource_list.addItem(file_path)
        self.status_label.setText(f"{self.resource_list.count()} resource(s) ready.")

    def file_paths(self) -> list[str]:
        return [self.resource_list.item(index).text() for index in range(self.resource_list.count())]

    def set_running(self, running: bool, status: str) -> None:
        self.add_button.setEnabled(not running)
        self.process_button.setEnabled(not running)
        self.status_label.setText(status)
