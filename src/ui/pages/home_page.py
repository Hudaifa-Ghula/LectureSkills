from __future__ import annotations

from typing import Callable

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QHBoxLayout, QLabel, QListWidget, QListWidgetItem, QPushButton, QVBoxLayout, QWidget
import qtawesome as qta

from src.core.project import Project


class HomePage(QWidget):
    def __init__(self, on_create: Callable[[], None], on_open: Callable[[Project], None], on_delete: Callable[[Project], None]) -> None:
        super().__init__()
        self.on_create = on_create
        self.on_open = on_open
        self.on_delete = on_delete
        self.projects: list[Project] = []

        heading = QLabel("LecturerSkill Projects")
        heading.setProperty("heading", True)
        self.project_list = QListWidget()
        self.project_list.itemDoubleClicked.connect(self._open_selected)

        create_button = QPushButton(" New Project")
        create_button.setIcon(qta.icon("fa5s.plus", color="white"))
        create_button.clicked.connect(self.on_create)

        delete_button = QPushButton(" Delete Selected")
        delete_button.setIcon(qta.icon("fa5s.trash", color="white"))
        delete_button.clicked.connect(self._delete_selected)

        layout = QVBoxLayout(self)
        layout.addWidget(heading)
        subheading = QLabel("Open an existing lecture project or create a new one.")
        subheading.setProperty("subheading", True)
        layout.addWidget(subheading)
        layout.addWidget(self.project_list, 1)

        row = QHBoxLayout()
        row.addStretch(1)
        row.addWidget(delete_button)
        row.addWidget(create_button)
        layout.addLayout(row)
        layout.setAlignment(Qt.AlignTop)

    def set_projects(self, projects: list[Project]) -> None:
        self.projects = projects
        self.project_list.clear()
        for project in projects:
            item = QListWidgetItem(f"{project.title}  |  {project.status}  |  {project.updated_at[:19]}")
            self.project_list.addItem(item)

    def _open_selected(self, item: QListWidgetItem) -> None:
        index = self.project_list.row(item)
        if 0 <= index < len(self.projects):
            self.on_open(self.projects[index])

    def _delete_selected(self) -> None:
        item = self.project_list.currentItem()
        if not item:
            return
        index = self.project_list.row(item)
        if 0 <= index < len(self.projects):
            self.on_delete(self.projects[index])
