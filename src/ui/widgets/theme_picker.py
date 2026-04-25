from __future__ import annotations

from PySide6.QtWidgets import QComboBox


class ThemePicker(QComboBox):
    def __init__(self) -> None:
        super().__init__()
        self.addItems(["midnight_executive", "coral_energy", "charcoal_minimal", "ocean_gradient", "custom"])
