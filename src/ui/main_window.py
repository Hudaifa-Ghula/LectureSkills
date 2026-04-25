from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import QObject, QThread, Qt, Signal, QSize
from PySide6.QtGui import QGuiApplication, QPixmap, QIcon, QPainter
import qtawesome as qta
from PySide6.QtWidgets import (
    QHBoxLayout,
    QInputDialog,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from src.core.converter import ResourceConverter
from src.core.generator import GenerationArtifacts, LectureGenerator
from src.core.pdf_exporter import PdfExporter
from src.core.pptx_builder import PptxBuilder
from src.core.project import Project, ProjectManager
from src.core.settings import AppSettings, SettingsManager
from src.ui.pages.generate_page import GeneratePage
from src.ui.pages.home_page import HomePage
from src.ui.pages.outline_page import OutlinePage
from src.ui.pages.parameters_page import ParametersPage
from src.ui.pages.resources_page import ResourcesPage
from src.ui.pages.settings_page import SettingsPage


class OutlineWorker(QObject):
    finished = Signal(str)
    error = Signal(str)

    def __init__(self, generator: LectureGenerator, extracted_text: str, project: Project, settings: AppSettings) -> None:
        super().__init__()
        self.generator = generator
        self.extracted_text = extracted_text
        self.project = project
        self.settings = settings

    def run(self) -> None:
        try:
            outline = self.generator.generate_outline(self.extracted_text, self.project, self.settings)
        except Exception as exc:
            self.error.emit(str(exc))
        else:
            self.finished.emit(outline)


class LectureWorker(QObject):
    progress = Signal(str, int)
    log = Signal(str)
    finished = Signal()
    error = Signal(str)

    def __init__(
        self,
        generator: LectureGenerator,
        pptx_builder: PptxBuilder,
        pdf_exporter: PdfExporter,
        project_manager: ProjectManager,
        project: Project,
        settings: AppSettings,
        extracted_text: str,
        outline_md: str,
        project_dir: Path,
        theme_path: Path | None,
    ) -> None:
        super().__init__()
        self.generator = generator
        self.pptx_builder = pptx_builder
        self.pdf_exporter = pdf_exporter
        self.project_manager = project_manager
        self.project = project
        self.settings = settings
        self.extracted_text = extracted_text
        self.outline_md = outline_md
        self.project_dir = project_dir
        self.theme_path = theme_path

    def run(self) -> None:
        try:
            outline_md = self.outline_md or self.generator.generate_outline(self.extracted_text, self.project, self.settings)
            self.progress.emit("Generating lecture notes...", 25)
            notes_md = self.generator.generate_notes(self.extracted_text, outline_md, self.project, self.settings)
            self.log.emit("Lecture notes generated.")

            self.progress.emit("Generating slide content...", 55)
            slides = self.generator.generate_slides(self.extracted_text, outline_md, notes_md, self.project, self.settings)
            self.log.emit("Slide JSON generated and validated.")

            artifacts = GenerationArtifacts(outline_md=outline_md, notes_md=notes_md, slides=slides)
            self.generator.save_artifacts(self.project_dir, artifacts)

            self.progress.emit("Building PowerPoint...", 80)
            self.pptx_builder.build(slides, self.project_dir / "output.pptx", self.theme_path, self.project)
            self.log.emit("PowerPoint exported.")

            self.progress.emit("Exporting PDF notes...", 95)
            self.pdf_exporter.export_markdown(notes_md, self.project_dir / "lecture_notes.pdf")
            self.log.emit("PDF notes exported.")

            self.project.status = "completed"
            self.project_manager.save_project(self.project)
            self.progress.emit("Completed.", 100)
            self.finished.emit()
        except Exception as exc:
            self.project.status = "failed"
            self.project_manager.save_project(self.project)
            self.error.emit(str(exc))


class ResourceProcessingWorker(QObject):
    finished = Signal(int)
    error = Signal(str)

    def __init__(self, converter: ResourceConverter, project_manager: ProjectManager, project: Project, file_paths: list[str]) -> None:
        super().__init__()
        self.converter = converter
        self.project_manager = project_manager
        self.project = project
        self.file_paths = file_paths

    def run(self) -> None:
        try:
            copied = self.project_manager.copy_resources(self.project, self.file_paths)
            merged = self.converter.convert_files(copied)
            project_dir = self.project_manager.get_project_path(self.project)
            self.converter.save_merged_output(project_dir / "extracted_text.md", merged)
            self.project.status = "resources_processed"
            self.project_manager.save_project(self.project)
            self.finished.emit(len(copied))
        except Exception as exc:
            self.error.emit(str(exc))


class MainWindow(QMainWindow):
    def __init__(self, base_dir: Path, settings_manager: SettingsManager, project_manager: ProjectManager) -> None:
        super().__init__()
        self.base_dir = base_dir
        self.settings_manager = settings_manager
        self.project_manager = project_manager
        self.converter = ResourceConverter()
        self.generator = LectureGenerator(base_dir / "src" / "skills")
        self.pptx_builder = PptxBuilder()
        self.pdf_exporter = PdfExporter()
        self.settings = self.settings_manager.load()
        self.current_project: Project | None = None

        self.sidebar = QListWidget()
        self.sidebar.setObjectName("sidebar")
        self.sidebar.setFixedWidth(240)
        self.sidebar.setIconSize(QSize(20, 20))
        self.sidebar.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        
        nav_items = [
            ("Home", "fa5s.home"),
            ("Resources", "fa5s.folder-open"),
            ("Parameters", "fa5s.sliders-h"),
            ("Outline", "fa5s.list-ul"),
            ("Generate", "fa5s.magic"),
            ("Settings", "fa5s.cog")
        ]
        
        for text, icon_name in nav_items:
            item = QListWidgetItem(f"  {text}")
            item.setIcon(qta.icon(icon_name, color='#e4e4e7'))
            self.sidebar.addItem(item)
            
        self.sidebar.currentRowChanged.connect(self._navigate)

        self.stack = QStackedWidget()
        self.home_page = HomePage(self._create_project, self._open_project, self._delete_project)
        self.resources_page = ResourcesPage(self._process_resources)
        self.parameters_page = ParametersPage(self._save_parameters)
        self.outline_page = OutlinePage(self._generate_outline, self._accept_outline)
        self.generate_page = GeneratePage(self._generate_lecture)
        self.settings_page = SettingsPage(self._save_settings)

        for page in [
            self.home_page,
            self.resources_page,
            self.parameters_page,
            self.outline_page,
            self.generate_page,
            self.settings_page,
        ]:
            self.stack.addWidget(page)

        logo_pixmap = QPixmap(str(self.base_dir / "logo.png"))
        
        refresh_button = QPushButton(" Refresh Projects")
        refresh_button.setIcon(qta.icon("fa5s.sync-alt", color="white"))
        refresh_button.clicked.connect(self._refresh_projects)

        top_bar = QHBoxLayout()
        top_bar.addStretch(1)
        top_bar.addWidget(refresh_button)

        content = QVBoxLayout()
        content.setContentsMargins(40, 30, 40, 30)
        content.setSpacing(20)
        content.addLayout(top_bar)
        content.addWidget(self.stack, 1)

        main_layout = QHBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        main_layout.addWidget(self.sidebar, 0)
        main_layout.addLayout(content, 1)

        container = QWidget()
        container.setLayout(main_layout)
        self.setCentralWidget(container)
        self.setWindowTitle("LecturerSkill")
        self.setWindowIcon(QIcon(str(self.base_dir / "logo.png")))
        self.setFixedSize(1200, 800)
        self._center_on_screen()
        self._resource_thread: QThread | None = None
        self._resource_worker: ResourceProcessingWorker | None = None
        self._outline_thread: QThread | None = None
        self._outline_worker: OutlineWorker | None = None
        self._lecture_thread: QThread | None = None
        self._lecture_worker: LectureWorker | None = None

        # Watermark
        self.watermark_label = QLabel(self)
        self.watermark_label.setStyleSheet("background: transparent;")
        if not logo_pixmap.isNull():
            watermark_pixmap = logo_pixmap.scaled(300, 300, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
            
            transparent_pixmap = QPixmap(watermark_pixmap.size())
            transparent_pixmap.fill(Qt.GlobalColor.transparent)
            painter = QPainter(transparent_pixmap)
            painter.setOpacity(0.2)
            painter.drawPixmap(0, 0, watermark_pixmap)
            painter.end()
            
            self.watermark_label.setPixmap(transparent_pixmap)
            self.watermark_label.resize(transparent_pixmap.size())
            
            self.watermark_label.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)

        self.settings_page.load_settings(self.settings)
        self._refresh_projects()
        self.sidebar.setCurrentRow(0)

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        if hasattr(self, 'watermark_label') and self.watermark_label.pixmap():
            sidebar_width = 240
            content_width = self.width() - sidebar_width
            x = sidebar_width + (content_width - self.watermark_label.width()) // 2
            y = (self.height() - self.watermark_label.height()) // 2
            self.watermark_label.move(x, y)

    def _center_on_screen(self) -> None:
        screen = QGuiApplication.primaryScreen()
        if not screen:
            return
        frame = self.frameGeometry()
        frame.moveCenter(screen.availableGeometry().center())
        self.move(frame.topLeft())

    def _navigate(self, index: int) -> None:
        self.stack.setCurrentIndex(index)
        if hasattr(self, 'watermark_label'):
            self.watermark_label.setVisible(index not in (2, 5))

    def _refresh_projects(self) -> None:
        self.home_page.set_projects(self.project_manager.list_projects())

    def _require_project(self) -> Project | None:
        if self.current_project is None:
            QMessageBox.warning(self, "No Project", "Create or open a project first.")
            return None
        return self.current_project

    def _create_project(self) -> None:
        title, accepted = QInputDialog.getText(self, "New Project", "Lecture title")
        if not accepted:
            return
        self.current_project = self.project_manager.create_project(title)
        self.current_project.provider_name = self.settings.default_provider
        if self.current_project.provider_name == "groq":
            self.current_project.model_name = self.settings.default_model_groq
        elif self.current_project.provider_name == "openrouter":
            self.current_project.model_name = self.settings.default_model_openrouter
        else:
            self.current_project.model_name = self.settings.default_model_gemini
        self.current_project.university = self.settings.university_name
        self.current_project.logo_path = self.settings.university_logo_path
        self.project_manager.save_project(self.current_project)
        self.parameters_page.load_project(self.current_project)
        self._refresh_projects()
        self.sidebar.setCurrentRow(1)

    def _open_project(self, project: Project) -> None:
        self.current_project = project
        self.parameters_page.load_project(project)
        project_dir = self.project_manager.get_project_path(project)
        outline_path = project_dir / "outline.md"
        if outline_path.exists():
            self.outline_page.editor.setPlainText(outline_path.read_text(encoding="utf-8"))
        self.sidebar.setCurrentRow(1)

    def _delete_project(self, project: Project) -> None:
        confirm = QMessageBox.question(self, "Delete Project", f"Are you sure you want to delete '{project.title}'?\nThis cannot be undone.")
        if confirm == QMessageBox.StandardButton.Yes:
            self.project_manager.delete_project(project)
            if self.current_project and self.current_project.id == project.id:
                self.current_project = None
            self._refresh_projects()

    def _save_settings(self, settings: AppSettings) -> None:
        self.settings = settings
        self.settings_manager.save(settings)
        QMessageBox.information(self, "Saved", "Settings saved.")

    def _process_resources(self) -> None:
        project = self._require_project()
        if not project:
            return
        self.settings = self.settings_manager.load()
        if self._resource_thread is not None:
            QMessageBox.information(self, "Busy", "Resource processing is already running.")
            return
        file_paths = self.resources_page.file_paths()
        if not file_paths:
            QMessageBox.warning(self, "No Resources", "Add at least one resource file.")
            return
        self.resources_page.set_running(True, "Processing resources...")
        self._resource_thread = QThread(self)
        self._resource_worker = ResourceProcessingWorker(self.converter, self.project_manager, project, file_paths)
        self._resource_worker.moveToThread(self._resource_thread)
        self._resource_thread.started.connect(self._resource_worker.run)
        self._resource_worker.finished.connect(self._on_resource_processing_finished)
        self._resource_worker.error.connect(self._on_resource_processing_error)
        self._resource_worker.finished.connect(self._resource_thread.quit)
        self._resource_worker.error.connect(self._resource_thread.quit)
        self._resource_thread.finished.connect(self._cleanup_resource_thread)
        self._resource_thread.start()

    def _on_resource_processing_finished(self, count: int) -> None:
        self.resources_page.set_running(False, f"Processed {count} resource(s).")
        self._refresh_projects()

    def _on_resource_processing_error(self, message: str) -> None:
        self.resources_page.set_running(False, f"Failed: {message}")
        QMessageBox.critical(self, "Resource Error", message)

    def _cleanup_resource_thread(self) -> None:
        if self._resource_worker is not None:
            self._resource_worker.deleteLater()
        if self._resource_thread is not None:
            self._resource_thread.deleteLater()
        self._resource_worker = None
        self._resource_thread = None

    def _save_parameters(self) -> None:
        project = self._require_project()
        if not project:
            return
        self._apply_parameters_to_current_project()
        QMessageBox.information(self, "Saved", "Project parameters saved.")
        self._refresh_projects()

    def _apply_parameters_to_current_project(self) -> Project | None:
        project = self._require_project()
        if not project:
            return None
        self.settings = self.settings_manager.load()
        self.parameters_page.apply_to_project(project)
        if project.provider_name == "groq":
            project.model_name = self.settings.default_model_groq
        elif project.provider_name == "openrouter":
            project.model_name = self.settings.default_model_openrouter
        else:
            project.model_name = self.settings.default_model_gemini
        self.project_manager.save_project(project)
        return project

    def _load_extracted_text(self, project: Project) -> str:
        path = self.project_manager.get_project_path(project) / "extracted_text.md"
        if not path.exists():
            raise RuntimeError("Process resources before generating content.")
        return path.read_text(encoding="utf-8")

    def _generate_outline(self) -> None:
        project = self._apply_parameters_to_current_project()
        if not project:
            return
        if self._outline_thread is not None:
            QMessageBox.information(self, "Busy", "Outline generation is already running.")
            return
        try:
            extracted_text = self._load_extracted_text(project)
        except Exception as exc:
            QMessageBox.critical(self, "Outline Error", str(exc))
            return

        self.outline_page.set_running(True, "Generating outline...")
        self._outline_thread = QThread(self)
        self._outline_worker = OutlineWorker(self.generator, extracted_text, project, self.settings)
        self._outline_worker.moveToThread(self._outline_thread)
        self._outline_thread.started.connect(self._outline_worker.run)
        self._outline_worker.finished.connect(self._on_outline_finished)
        self._outline_worker.error.connect(self._on_outline_error)
        self._outline_worker.finished.connect(self._outline_thread.quit)
        self._outline_worker.error.connect(self._outline_thread.quit)
        self._outline_thread.finished.connect(self._cleanup_outline_thread)
        self._outline_thread.start()

    def _on_outline_finished(self, outline: str) -> None:
        if not self.current_project:
            return
        self.outline_page.editor.setPlainText(outline)
        self.current_project.status = "outline_ready"
        self.project_manager.save_project(self.current_project)
        self.outline_page.set_running(False, "Outline ready.")
        self._refresh_projects()

    def _on_outline_error(self, message: str) -> None:
        self.outline_page.set_running(False, f"Failed: {message}")
        QMessageBox.critical(self, "Outline Error", message)

    def _cleanup_outline_thread(self) -> None:
        if self._outline_worker is not None:
            self._outline_worker.deleteLater()
        if self._outline_thread is not None:
            self._outline_thread.deleteLater()
        self._outline_worker = None
        self._outline_thread = None

    def _accept_outline(self) -> None:
        project = self._require_project()
        if not project:
            return
        project_dir = self.project_manager.get_project_path(project)
        (project_dir / "outline.md").write_text(self.outline_page.editor.toPlainText(), encoding="utf-8")
        self.sidebar.setCurrentRow(4)

    def _resolve_theme_path(self, project: Project) -> Path | None:
        if project.theme_mode == "custom" and project.custom_theme_path:
            custom = Path(project.custom_theme_path)
            if custom.exists():
                return custom
        theme = self.base_dir / "themes" / f"{project.theme_name}.pptx"
        return theme if theme.exists() else None

    def _generate_lecture(self) -> None:
        project = self._apply_parameters_to_current_project()
        if not project:
            return
        if self._lecture_thread is not None:
            QMessageBox.information(self, "Busy", "Lecture generation is already running.")
            return
        try:
            project_dir = self.project_manager.get_project_path(project)
            extracted_text = self._load_extracted_text(project)
        except Exception as exc:
            QMessageBox.critical(self, "Generation Error", str(exc))
            return

        project.status = "generating"
        self.project_manager.save_project(project)
        self.generate_page.log.clear()
        self.generate_page.set_running(True)
        self.generate_page.set_status("Preparing generation...", 5)

        self._lecture_thread = QThread(self)
        self._lecture_worker = LectureWorker(
            self.generator,
            self.pptx_builder,
            self.pdf_exporter,
            self.project_manager,
            project,
            self.settings,
            extracted_text,
            self.outline_page.editor.toPlainText().strip(),
            project_dir,
            self._resolve_theme_path(project),
        )
        self._lecture_worker.moveToThread(self._lecture_thread)
        self._lecture_thread.started.connect(self._lecture_worker.run)
        self._lecture_worker.progress.connect(self.generate_page.set_status)
        self._lecture_worker.log.connect(self.generate_page.append_log)
        self._lecture_worker.finished.connect(self._on_lecture_finished)
        self._lecture_worker.error.connect(self._on_lecture_error)
        self._lecture_worker.finished.connect(self._lecture_thread.quit)
        self._lecture_worker.error.connect(self._lecture_thread.quit)
        self._lecture_thread.finished.connect(self._cleanup_lecture_thread)
        self._lecture_thread.start()

    def _on_lecture_finished(self) -> None:
        self.generate_page.set_running(False)
        self._refresh_projects()
        QMessageBox.information(self, "Done", "Lecture files generated successfully.")

    def _on_lecture_error(self, message: str) -> None:
        self.generate_page.set_running(False)
        self.generate_page.set_status(f"Failed: {message}", 0)
        self.generate_page.append_log(message)
        self._refresh_projects()
        QMessageBox.critical(self, "Generation Error", message)

    def _cleanup_lecture_thread(self) -> None:
        if self._lecture_worker is not None:
            self._lecture_worker.deleteLater()
        if self._lecture_thread is not None:
            self._lecture_thread.deleteLater()
        self._lecture_worker = None
        self._lecture_thread = None
