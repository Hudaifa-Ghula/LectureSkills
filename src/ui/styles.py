APP_STYLE = """
/* Obsidian & Violet Premium Theme */
QWidget {
    background-color: #09090b;
    color: #fafafa;
    font-family: "Segoe UI", "Inter", sans-serif;
    font-size: 14px;
}

QMainWindow, QStackedWidget {
    background-color: #09090b;
}

/* Sidebar styling */
QListWidget#sidebar {
    background-color: #18181b;
    border: none;
    border-right: 1px solid #27272a;
    padding: 16px 0px;
}

QListWidget#sidebar::item {
    padding: 12px 20px;
    margin: 4px 16px;
    border-radius: 8px;
    color: #a1a1aa;
}

QListWidget#sidebar::item:hover {
    background-color: #27272a;
    color: #fafafa;
}

QListWidget#sidebar::item:selected {
    background-color: #8b5cf6;
    color: #ffffff;
    font-weight: 600;
}

/* Buttons */
QPushButton {
    background-color: #8b5cf6;
    border: none;
    border-radius: 6px;
    padding: 10px 18px;
    color: #ffffff;
    font-weight: 600;
}

QPushButton:hover {
    background-color: #7c3aed;
}

QPushButton:pressed {
    background-color: #6d28d9;
}

QPushButton:disabled {
    background-color: #3f3f46;
    color: #a1a1aa;
}

/* Inputs and Forms */
QLineEdit, QTextEdit, QPlainTextEdit, QSpinBox, QComboBox {
    background-color: #18181b;
    border: 1px solid #27272a;
    border-radius: 6px;
    padding: 10px 14px;
    color: #fafafa;
    selection-background-color: #8b5cf6;
}

QLineEdit:focus, QTextEdit:focus, QPlainTextEdit:focus, QSpinBox:focus, QComboBox:focus {
    border: 1px solid #8b5cf6;
    background-color: #09090b;
}

/* Combo box drop-down */
QComboBox::drop-down {
    border: none;
    width: 30px;
}

QComboBox::down-arrow {
    image: none;
    border-left: 5px solid transparent;
    border-right: 5px solid transparent;
    border-top: 5px solid #a1a1aa;
    margin-right: 10px;
}

QComboBox QAbstractItemView {
    background-color: #18181b;
    border: 1px solid #27272a;
    border-radius: 6px;
    selection-background-color: #8b5cf6;
    outline: none;
}

/* Checkbox */
QCheckBox {
    spacing: 10px;
}
QCheckBox::indicator {
    width: 18px;
    height: 18px;
    border-radius: 4px;
    border: 1px solid #27272a;
    background-color: #18181b;
}
QCheckBox::indicator:checked {
    background-color: #8b5cf6;
    border: 1px solid #8b5cf6;
    image: url(); /* In a full app we'd put a check svg here, but background color is ok for now */
}

/* Headings */
QLabel[heading="true"] {
    font-size: 26px;
    font-weight: 700;
    color: #fafafa;
    padding-bottom: 4px;
}

QLabel[subheading="true"] {
    font-size: 16px;
    font-weight: 600;
    color: #a1a1aa;
}

/* Form Layout adjustments */
QFormLayout {
    spacing: 16px;
}

/* Scrollbars */
QScrollBar:vertical {
    background: transparent;
    width: 12px;
    margin: 0px;
}

QScrollBar::handle:vertical {
    background: #3f3f46;
    min-height: 20px;
    border-radius: 6px;
    margin: 2px;
}

QScrollBar::handle:vertical:hover {
    background: #52525b;
}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0px;
}

QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {
    background: transparent;
}
"""
