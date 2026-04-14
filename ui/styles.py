"""Feuille de style QSS — Thème clair pour TaskManager."""

LIGHT_THEME = """
/* ── Global ─────────────────────────────────────────── */
QMainWindow, QDialog {
    background-color: #F5F6FA;
    font-family: "Segoe UI", sans-serif;
    font-size: 13px;
    color: #2C3E50;
}

QWidget {
    font-family: "Segoe UI", sans-serif;
    color: #2C3E50;
}

/* ── Barre d'outils ─────────────────────────────────── */
QToolBar {
    background-color: #FFFFFF;
    border-bottom: 1px solid #E0E0E0;
    padding: 6px 10px;
    spacing: 8px;
}

QToolBar QToolButton {
    background-color: #3498DB;
    color: white;
    border: none;
    border-radius: 6px;
    padding: 8px 16px;
    font-weight: bold;
    font-size: 13px;
}

QToolBar QToolButton:hover {
    background-color: #2980B9;
}

QToolBar QToolButton:pressed {
    background-color: #2471A3;
}

/* ── Boutons génériques ─────────────────────────────── */
QPushButton {
    background-color: #3498DB;
    color: white;
    border: none;
    border-radius: 6px;
    padding: 8px 18px;
    font-size: 13px;
    font-weight: 500;
    min-height: 20px;
}

QPushButton:hover {
    background-color: #2980B9;
}

QPushButton:pressed {
    background-color: #2471A3;
}

QPushButton:disabled {
    background-color: #BDC3C7;
    color: #7F8C8D;
}

QPushButton[cssClass="danger"] {
    background-color: #E74C3C;
}

QPushButton[cssClass="danger"]:hover {
    background-color: #C0392B;
}

QPushButton[cssClass="secondary"] {
    background-color: #95A5A6;
}

QPushButton[cssClass="secondary"]:hover {
    background-color: #7F8C8D;
}

/* ── Champs de saisie ───────────────────────────────── */
QLineEdit, QTextEdit, QSpinBox, QDoubleSpinBox {
    background-color: #FFFFFF;
    border: 1px solid #D5D8DC;
    border-radius: 6px;
    padding: 8px 12px;
    font-size: 13px;
    color: #2C3E50;
    selection-background-color: #3498DB;
}

QLineEdit:focus, QTextEdit:focus, QSpinBox:focus {
    border: 2px solid #3498DB;
    padding: 7px 11px;
}

QLineEdit::placeholder {
    color: #AEB6BF;
}

/* ── ComboBox ───────────────────────────────────────── */
QComboBox {
    background-color: #FFFFFF;
    border: 1px solid #D5D8DC;
    border-radius: 6px;
    padding: 8px 12px;
    font-size: 13px;
    color: #2C3E50;
    min-width: 100px;
}

QComboBox:focus {
    border: 2px solid #3498DB;
}

QComboBox::drop-down {
    border: none;
    width: 30px;
}

QComboBox QAbstractItemView {
    background-color: #FFFFFF;
    border: 1px solid #D5D8DC;
    border-radius: 4px;
    selection-background-color: #EBF5FB;
    selection-color: #2C3E50;
    padding: 4px;
}

/* ── DateTimeEdit ───────────────────────────────────── */
QDateTimeEdit, QDateEdit {
    background-color: #FFFFFF;
    border: 1px solid #D5D8DC;
    border-radius: 6px;
    padding: 8px 12px;
    font-size: 13px;
    color: #2C3E50;
}

QDateTimeEdit:focus, QDateEdit:focus {
    border: 2px solid #3498DB;
}

/* ── ScrollArea ─────────────────────────────────────── */
QScrollArea {
    border: none;
    background-color: transparent;
}

QScrollBar:vertical {
    background-color: #F0F0F0;
    width: 8px;
    border-radius: 4px;
}

QScrollBar::handle:vertical {
    background-color: #C0C0C0;
    border-radius: 4px;
    min-height: 30px;
}

QScrollBar::handle:vertical:hover {
    background-color: #A0A0A0;
}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0px;
}

QScrollBar:horizontal {
    background-color: #F0F0F0;
    height: 8px;
    border-radius: 4px;
}

QScrollBar::handle:horizontal {
    background-color: #C0C0C0;
    border-radius: 4px;
    min-width: 30px;
}

/* ── Labels ─────────────────────────────────────────── */
QLabel {
    color: #2C3E50;
    font-size: 13px;
}

QLabel[cssClass="title"] {
    font-size: 18px;
    font-weight: bold;
}

QLabel[cssClass="subtitle"] {
    font-size: 14px;
    font-weight: 600;
    color: #34495E;
}

QLabel[cssClass="muted"] {
    color: #95A5A6;
    font-size: 11px;
}

/* ── GroupBox ────────────────────────────────────────── */
QGroupBox {
    background-color: #FFFFFF;
    border: 1px solid #E0E0E0;
    border-radius: 8px;
    margin-top: 12px;
    padding: 16px;
    font-weight: bold;
}

QGroupBox::title {
    subcontrol-origin: margin;
    left: 16px;
    padding: 0 6px;
}

/* ── TabWidget ──────────────────────────────────────── */
QTabWidget::pane {
    border: 1px solid #E0E0E0;
    border-radius: 0 0 8px 8px;
    background-color: #FFFFFF;
}

QTabBar::tab {
    background-color: #ECF0F1;
    border: 1px solid #D5D8DC;
    border-bottom: none;
    border-radius: 6px 6px 0 0;
    padding: 8px 20px;
    margin-right: 2px;
    font-size: 13px;
}

QTabBar::tab:selected {
    background-color: #FFFFFF;
    border-bottom: 2px solid #3498DB;
    font-weight: bold;
}

QTabBar::tab:hover:!selected {
    background-color: #D6DBDF;
}

/* ── ListWidget ─────────────────────────────────────── */
QListWidget {
    background-color: #FFFFFF;
    border: 1px solid #E0E0E0;
    border-radius: 6px;
    padding: 4px;
    font-size: 13px;
}

QListWidget::item {
    padding: 8px 12px;
    border-radius: 4px;
}

QListWidget::item:selected {
    background-color: #EBF5FB;
    color: #2C3E50;
}

QListWidget::item:hover:!selected {
    background-color: #F8F9FA;
}

/* ── CheckBox ───────────────────────────────────────── */
QCheckBox {
    spacing: 8px;
    font-size: 13px;
}

QCheckBox::indicator {
    width: 18px;
    height: 18px;
    border-radius: 4px;
    border: 2px solid #BDC3C7;
    background-color: #FFFFFF;
}

QCheckBox::indicator:checked {
    background-color: #3498DB;
    border-color: #3498DB;
}

/* ── StatusBar ──────────────────────────────────────── */
QStatusBar {
    background-color: #FFFFFF;
    border-top: 1px solid #E0E0E0;
    font-size: 12px;
    color: #7F8C8D;
    padding: 4px;
}

/* ── Menu contextuel ────────────────────────────────── */
QMenu {
    background-color: #FFFFFF;
    border: 1px solid #E0E0E0;
    border-radius: 8px;
    padding: 6px;
}

QMenu::item {
    padding: 8px 30px 8px 16px;
    border-radius: 4px;
    font-size: 13px;
}

QMenu::item:selected {
    background-color: #EBF5FB;
}

/* ── Dialog ─────────────────────────────────────────── */
QDialog {
    background-color: #F5F6FA;
}

/* ── Tooltip ────────────────────────────────────────── */
QToolTip {
    background-color: #34495E;
    color: white;
    border: none;
    border-radius: 4px;
    padding: 6px 10px;
    font-size: 12px;
}
"""
