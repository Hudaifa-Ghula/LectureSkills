from __future__ import annotations

import sys
from pathlib import Path

from PySide6.QtWidgets import QApplication

from src.core.settings import SettingsManager
from src.core.project import ProjectManager
from src.ui.main_window import MainWindow
from src.ui.styles import APP_STYLE


def main() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName("LecturerSkill")
    app.setStyleSheet(APP_STYLE)

    base_dir = Path(__file__).resolve().parent
    settings_manager = SettingsManager(base_dir / "config" / "settings.json")
    project_manager = ProjectManager(base_dir / "projects")

    window = MainWindow(base_dir, settings_manager, project_manager)
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
