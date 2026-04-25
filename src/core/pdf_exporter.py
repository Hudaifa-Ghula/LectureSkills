from __future__ import annotations

from pathlib import Path

import markdown
from PySide6.QtCore import QMarginsF
from PySide6.QtGui import QTextDocument, QPageLayout, QPageSize
from PySide6.QtPrintSupport import QPrinter


class PdfExporter:
    def export_markdown(self, markdown_text: str, output_path: Path) -> None:
        html = markdown.markdown(markdown_text, extensions=["extra", "fenced_code"])
        document = QTextDocument()
        document.setHtml(html)

        printer = QPrinter()
        printer.setOutputFormat(QPrinter.PdfFormat)
        printer.setOutputFileName(str(output_path))
        printer.setPageSize(QPageSize(QPageSize.A4))
        printer.setPageMargins(QMarginsF(16, 16, 16, 16), QPageLayout.Millimeter)

        document.print_(printer)
