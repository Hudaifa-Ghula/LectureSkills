from __future__ import annotations

from typing import Callable

from PySide6.QtWidgets import QComboBox, QFileDialog, QFormLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton, QVBoxLayout, QWidget
import qtawesome as qta

from src.core.settings import AppSettings


class SettingsPage(QWidget):
    def __init__(self, on_save: Callable[[AppSettings], None]) -> None:
        super().__init__()
        self.on_save = on_save
        self.provider_combo = QComboBox()
        self.provider_combo.addItems(["gemini", "groq", "openrouter"])
        self.gemini_key = QLineEdit()
        self.gemini_key.setEchoMode(QLineEdit.Password)
        self.groq_key = QLineEdit()
        self.groq_key.setEchoMode(QLineEdit.Password)
        self.openrouter_key = QLineEdit()
        self.openrouter_key.setEchoMode(QLineEdit.Password)
        self.gemini_model = QLineEdit()
        self.groq_model = QLineEdit()
        self.openrouter_model = QLineEdit()
        self.openrouter_model.setPlaceholderText("e.g. google/gemini-2.0-flash-exp:free")
        self.university_name = QLineEdit()
        self.university_logo_path = QLineEdit()

        heading = QLabel("Settings")
        heading.setProperty("heading", True)

        form = QFormLayout()
        form.addRow("Default provider", self.provider_combo)
        form.addRow("Gemini API key", self.gemini_key)
        form.addRow("Gemini model", self.gemini_model)
        form.addRow("Groq API key", self.groq_key)
        form.addRow("Groq model", self.groq_model)
        form.addRow("OpenRouter API key", self.openrouter_key)
        form.addRow("OpenRouter model", self.openrouter_model)
        
        logo_layout = QHBoxLayout()
        logo_layout.addWidget(self.university_logo_path)
        pick_logo = QPushButton("Browse")
        pick_logo.clicked.connect(self._pick_logo)
        logo_layout.addWidget(pick_logo)
        
        form.addRow("Default University Name", self.university_name)
        form.addRow("Default University Logo", logo_layout)

        save_button = QPushButton(" Save Settings")
        save_button.setIcon(qta.icon("fa5s.save", color="white"))
        save_button.clicked.connect(self._save)

        layout = QVBoxLayout(self)
        layout.addWidget(heading)
        layout.addLayout(form)
        layout.addWidget(save_button)
        layout.addStretch(1)

    def load_settings(self, settings: AppSettings) -> None:
        self.provider_combo.setCurrentText(settings.default_provider)
        self.gemini_key.setText(settings.gemini_api_key)
        self.groq_key.setText(settings.groq_api_key)
        self.openrouter_key.setText(settings.openrouter_api_key)
        self.gemini_model.setText(settings.default_model_gemini)
        self.groq_model.setText(settings.default_model_groq)
        self.openrouter_model.setText(settings.default_model_openrouter)
        self.university_name.setText(settings.university_name)
        self.university_logo_path.setText(settings.university_logo_path)

    def _pick_logo(self) -> None:
        path, _ = QFileDialog.getOpenFileName(self, "Select University Logo", "", "Images (*.png *.jpg *.jpeg *.bmp)")
        if path:
            self.university_logo_path.setText(path)

    def _save(self) -> None:
        settings = AppSettings(
            default_provider=self.provider_combo.currentText(),
            default_model_gemini=self.gemini_model.text().strip() or "gemini-2.0-flash",
            default_model_groq=self.groq_model.text().strip() or "llama-3.3-70b-versatile",
            default_model_openrouter=self.openrouter_model.text().strip() or "google/gemini-2.0-flash-exp:free",
            gemini_api_key=self.gemini_key.text().strip(),
            groq_api_key=self.groq_key.text().strip(),
            openrouter_api_key=self.openrouter_key.text().strip(),
            university_name=self.university_name.text().strip(),
            university_logo_path=self.university_logo_path.text().strip(),
        )
        self.on_save(settings)
