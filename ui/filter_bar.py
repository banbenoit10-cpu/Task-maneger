"""Barre de filtres pour le Kanban."""

from PyQt6.QtWidgets import (
    QWidget, QHBoxLayout, QComboBox, QDateEdit, QPushButton, QLabel, QLineEdit
)
from PyQt6.QtCore import pyqtSignal, QDate, Qt
from PyQt6.QtGui import QFont

from services.task_service import TaskService
from utils.constants import Priority


class FilterBar(QWidget):
    """Barre de filtres horizontale au-dessus du Kanban."""

    filters_changed = pyqtSignal(dict)  # Émet les filtres courants

    def __init__(self, parent=None):
        super().__init__(parent)
        self.task_service = TaskService()
        self._build_ui()

    def _build_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(16, 8, 16, 8)
        layout.setSpacing(12)

        # ── Recherche ──
        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("🔍 Rechercher une tâche...")
        self.search_edit.setMinimumWidth(200)
        self.search_edit.setMaximumWidth(300)
        self.search_edit.textChanged.connect(self._emit_filters)
        layout.addWidget(self.search_edit)

        # ── Séparateur ──
        layout.addWidget(self._separator())

        # ── Priorité ──
        layout.addWidget(QLabel("Priorité :"))
        self.priority_combo = QComboBox()
        self.priority_combo.addItem("Toutes", None)
        for p in Priority:
            self.priority_combo.addItem(p.value, p.value)
        self.priority_combo.currentIndexChanged.connect(self._emit_filters)
        layout.addWidget(self.priority_combo)

        # ── Catégorie ──
        layout.addWidget(QLabel("Catégorie :"))
        self.category_combo = QComboBox()
        self.category_combo.addItem("Toutes", None)
        self.category_combo.currentIndexChanged.connect(self._emit_filters)
        layout.addWidget(self.category_combo)

        # ── Date début ──
        layout.addWidget(QLabel("Du :"))
        self.start_date = QDateEdit()
        self.start_date.setCalendarPopup(True)
        self.start_date.setSpecialValueText("—")
        self.start_date.setDate(QDate(2000, 1, 1))  # Valeur spéciale
        self.start_date.dateChanged.connect(self._emit_filters)
        layout.addWidget(self.start_date)

        # ── Date fin ──
        layout.addWidget(QLabel("Au :"))
        self.end_date = QDateEdit()
        self.end_date.setCalendarPopup(True)
        self.end_date.setSpecialValueText("—")
        self.end_date.setDate(QDate(2000, 1, 1))
        self.end_date.dateChanged.connect(self._emit_filters)
        layout.addWidget(self.end_date)

        # ── Reset ──
        reset_btn = QPushButton("✕ Réinitialiser")
        reset_btn.setProperty("cssClass", "secondary")
        reset_btn.setMaximumWidth(130)
        reset_btn.clicked.connect(self.reset_filters)
        layout.addWidget(reset_btn)

        layout.addStretch()

    def _separator(self):
        sep = QWidget()
        sep.setFixedWidth(1)
        sep.setStyleSheet("background-color: #D5D8DC;")
        sep.setFixedHeight(30)
        return sep

    def reload_categories(self):
        """Recharge la liste des catégories."""
        current = self.category_combo.currentData()
        self.category_combo.blockSignals(True)
        self.category_combo.clear()
        self.category_combo.addItem("Toutes", None)
        categories = self.task_service.get_all_categories()
        for cat in categories:
            self.category_combo.addItem(f"● {cat.name}", cat.id)
        # Restaurer la sélection
        if current:
            idx = self.category_combo.findData(current)
            if idx >= 0:
                self.category_combo.setCurrentIndex(idx)
        self.category_combo.blockSignals(False)

    def reset_filters(self):
        """Remet tous les filtres à zéro."""
        self.search_edit.clear()
        self.priority_combo.setCurrentIndex(0)
        self.category_combo.setCurrentIndex(0)
        self.start_date.setDate(QDate(2000, 1, 1))
        self.end_date.setDate(QDate(2000, 1, 1))

    def _emit_filters(self):
        """Émet les filtres courants."""
        filters = {}

        search = self.search_edit.text().strip()
        if search:
            filters["search"] = search

        priority = self.priority_combo.currentData()
        if priority:
            filters["priority"] = priority

        cat_id = self.category_combo.currentData()
        if cat_id:
            filters["category_id"] = cat_id

        start = self.start_date.date()
        if start.year() > 2000:
            from datetime import datetime
            filters["start_date"] = datetime(start.year(), start.month(), start.day())

        end = self.end_date.date()
        if end.year() > 2000:
            from datetime import datetime
            filters["end_date"] = datetime(end.year(), end.month(), end.day(), 23, 59, 59)

        self.filters_changed.emit(filters)

    def get_current_filters(self) -> dict:
        """Retourne les filtres courants sous forme de dict."""
        filters = {}
        search = self.search_edit.text().strip()
        if search:
            filters["search"] = search
        priority = self.priority_combo.currentData()
        if priority:
            filters["priority"] = priority
        cat_id = self.category_combo.currentData()
        if cat_id:
            filters["category_id"] = cat_id
        return filters
