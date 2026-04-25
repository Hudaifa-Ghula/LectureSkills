from __future__ import annotations

from typing import Callable

from PySide6.QtWidgets import QCheckBox, QComboBox, QFileDialog, QFormLayout, QLabel, QLineEdit, QPushButton, QSpinBox, QVBoxLayout, QWidget
import qtawesome as qta

from src.core.project import Project
from src.ui.widgets.theme_picker import ThemePicker


class ParametersPage(QWidget):
    def __init__(self, on_save: Callable[[], None]) -> None:
        super().__init__()
        self.on_save = on_save
        self.title_edit = QLineEdit()
        self.language = QLineEdit()
        self.language.setPlaceholderText("Leave empty to match source material")
        self.provider = QComboBox()
        self.provider.addItems(["gemini", "groq", "openrouter"])
        self.duration = QSpinBox()
        self.duration.setRange(30, 180)
        self.duration.setSingleStep(15)
        self.duration.setValue(60)
        self.university = QLineEdit()
        self.logo_path = QLineEdit()
        self.theme = ThemePicker()
        self.custom_theme_path = QLineEdit()
        self.include_logo = QCheckBox("Include logo on title slide")

        heading = QLabel("Lecture Parameters")
        heading.setProperty("heading", True)

        pick_logo = QPushButton(" Choose Logo")
        pick_logo.setIcon(qta.icon("fa5s.image", color="white"))
        pick_logo.clicked.connect(self._pick_logo)
        
        pick_theme = QPushButton(" Choose Custom PPTX")
        pick_theme.setIcon(qta.icon("fa5s.file-powerpoint", color="white"))
        pick_theme.clicked.connect(self._pick_custom_theme)
        
        save_button = QPushButton(" Save Parameters")
        save_button.setIcon(qta.icon("fa5s.save", color="white"))
        save_button.clicked.connect(self.on_save)

        form = QFormLayout()
        form.addRow("Lecture title", self.title_edit)
        form.addRow("Language", self.language)
        form.addRow("Provider", self.provider)
        form.addRow("Duration (minutes)", self.duration)
        form.addRow("University", self.university)
        form.addRow("Logo path", self.logo_path)
        form.addRow("", pick_logo)
        form.addRow("Theme", self.theme)
        form.addRow("Custom template", self.custom_theme_path)
        form.addRow("", pick_theme)
        form.addRow("", self.include_logo)

        layout = QVBoxLayout(self)
        layout.addWidget(heading)
        layout.addLayout(form)
        layout.addWidget(save_button)
        layout.addStretch(1)

    def _pick_logo(self) -> None:
        file_path, _ = QFileDialog.getOpenFileName(self, "Choose Logo", "", "Images (*.png *.jpg *.jpeg *.bmp)")
        if file_path:
            self.logo_path.setText(file_path)

    def _pick_custom_theme(self) -> None:
        file_path, _ = QFileDialog.getOpenFileName(self, "Choose PowerPoint Template", "", "PowerPoint (*.pptx)")
        if file_path:
            self.custom_theme_path.setText(file_path)
            self.theme.setCurrentText("custom")

    def apply_to_project(self, project: Project) -> Project:
        project.title = self.title_edit.text().strip() or project.title
        project.language = self.language.text().strip()
        project.provider_name = self.provider.currentText()
        project.duration_minutes = self.duration.value()
        project.university = self.university.text().strip() or None
        project.logo_path = self.logo_path.text().strip() or None
        project.theme_name = self.theme.currentText()
        project.theme_mode = "custom" if project.theme_name == "custom" else "built_in"
        project.custom_theme_path = self.custom_theme_path.text().strip() or None
        project.include_logo_on_title = self.include_logo.isChecked()
        return project

    def load_project(self, project: Project) -> None:
        self.title_edit.setText(project.title)
        self.language.setText(project.language)
        self.provider.setCurrentText(project.provider_name or "groq")
        self.duration.setValue(project.duration_minutes)
        self.university.setText(project.university or "")
        self.logo_path.setText(project.logo_path or "")
        self.theme.setCurrentText(project.theme_name if project.theme_name else "midnight_executive")
        self.custom_theme_path.setText(project.custom_theme_path or "")
        self.include_logo.setChecked(project.include_logo_on_title)
