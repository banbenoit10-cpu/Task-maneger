"""Dialog de création / édition d'une tâche."""

from datetime import datetime, timedelta
from typing import Optional
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QFormLayout,
    QLineEdit, QTextEdit, QComboBox, QDateTimeEdit,
    QSpinBox, QPushButton, QLabel, QCheckBox, QScrollArea,
    QWidget, QGroupBox, QMessageBox, QFrame
)
from PyQt6.QtCore import Qt, QDateTime
from PyQt6.QtGui import QFont

from database.models import Task
from services.task_service import TaskService
from utils.constants import Status, Priority, Recurrence


class TaskDialog(QDialog):
    """Dialog pour créer ou éditer une tâche."""

    def __init__(self, parent=None, task: Optional[Task] = None):
        super().__init__(parent)
        self.task = task
        self.task_service = TaskService()
        self.is_edit = task is not None
        self.result_task: Optional[Task] = None

        self.setWindowTitle("Modifier la tâche" if self.is_edit else "Nouvelle tâche")
        self.setMinimumWidth(520)
        self.setMinimumHeight(600)
        self.setModal(True)

        self._build_ui()

        if self.is_edit:
            self._populate_from_task()

    def _build_ui(self):
        """Construit l'interface du dialog."""
        main_layout = QVBoxLayout(self)
        main_layout.setSpacing(16)
        main_layout.setContentsMargins(24, 24, 24, 24)

        # ── Titre du dialog ──
        header = QLabel("Modifier la tâche" if self.is_edit else "Nouvelle tâche")
        header.setProperty("cssClass", "title")
        font = QFont("Segoe UI", 18, QFont.Weight.Bold)
        header.setFont(font)
        main_layout.addWidget(header)

        # ── Scroll area pour le formulaire ──
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        form_container = QWidget()
        form_layout = QVBoxLayout(form_container)
        form_layout.setSpacing(12)

        # ── Titre ──
        self.title_edit = QLineEdit()
        self.title_edit.setPlaceholderText("Titre de la tâche...")
        title_font = QFont("Segoe UI", 14)
        self.title_edit.setFont(title_font)
        self.title_edit.setMinimumHeight(40)
        form_layout.addWidget(QLabel("Titre *"))
        form_layout.addWidget(self.title_edit)

        # ── Description ──
        self.desc_edit = QTextEdit()
        self.desc_edit.setPlaceholderText("Description (optionnel)...")
        self.desc_edit.setMaximumHeight(100)
        form_layout.addWidget(QLabel("Description"))
        form_layout.addWidget(self.desc_edit)

        # ── Priorité & Statut (côte à côte) ──
        row_ps = QHBoxLayout()
        # Priorité
        ps_left = QVBoxLayout()
        ps_left.addWidget(QLabel("Priorité"))
        self.priority_combo = QComboBox()
        for p in Priority:
            self.priority_combo.addItem(p.value, p.value)
        self.priority_combo.setCurrentIndex(1)  # Moyenne par défaut
        ps_left.addWidget(self.priority_combo)
        row_ps.addLayout(ps_left)

        # Statut
        ps_right = QVBoxLayout()
        ps_right.addWidget(QLabel("Statut"))
        self.status_combo = QComboBox()
        for s in Status:
            self.status_combo.addItem(s.value, s.value)
        ps_right.addWidget(self.status_combo)
        row_ps.addLayout(ps_right)

        form_layout.addLayout(row_ps)

        # ── Dates (côte à côte) ──
        dates_group = QGroupBox("Planification")
        dates_layout = QHBoxLayout(dates_group)

        dt_left = QVBoxLayout()
        dt_left.addWidget(QLabel("Date de début"))
        self.start_dt = QDateTimeEdit()
        self.start_dt.setCalendarPopup(True)
        self.start_dt.setDateTime(QDateTime.currentDateTime())
        self.start_dt.setDisplayFormat("dd/MM/yyyy HH:mm")
        self.start_dt.setSpecialValueText("Non défini")
        dt_left.addWidget(self.start_dt)
        dates_layout.addLayout(dt_left)

        dt_right = QVBoxLayout()
        dt_right.addWidget(QLabel("Date de fin"))
        self.end_dt = QDateTimeEdit()
        self.end_dt.setCalendarPopup(True)
        self.end_dt.setDateTime(QDateTime.currentDateTime().addSecs(3600))
        self.end_dt.setDisplayFormat("dd/MM/yyyy HH:mm")
        self.end_dt.setSpecialValueText("Non défini")
        dt_right.addWidget(self.end_dt)
        dates_layout.addLayout(dt_right)

        form_layout.addWidget(dates_group)

        # ── Récurrence ──
        rec_group = QGroupBox("Récurrence")
        rec_layout = QHBoxLayout(rec_group)

        rec_left = QVBoxLayout()
        rec_left.addWidget(QLabel("Type"))
        self.recurrence_combo = QComboBox()
        for r in Recurrence:
            self.recurrence_combo.addItem(r.value, r.value)
        self.recurrence_combo.currentIndexChanged.connect(self._on_recurrence_changed)
        rec_left.addWidget(self.recurrence_combo)
        rec_layout.addLayout(rec_left)

        rec_right = QVBoxLayout()
        rec_right.addWidget(QLabel("Jours (personnalisé)"))
        self.custom_days_spin = QSpinBox()
        self.custom_days_spin.setRange(1, 365)
        self.custom_days_spin.setValue(1)
        self.custom_days_spin.setSuffix(" jours")
        self.custom_days_spin.setEnabled(False)
        rec_right.addWidget(self.custom_days_spin)
        rec_layout.addLayout(rec_right)

        form_layout.addWidget(rec_group)

        # ── Rappel ──
        reminder_layout = QHBoxLayout()
        reminder_layout.addWidget(QLabel("Rappel avant le début :"))
        self.reminder_spin = QSpinBox()
        self.reminder_spin.setRange(0, 1440)
        self.reminder_spin.setValue(0)
        self.reminder_spin.setSuffix(" min")
        self.reminder_spin.setSpecialValueText("Pas de rappel")
        reminder_layout.addWidget(self.reminder_spin)
        reminder_layout.addStretch()
        form_layout.addLayout(reminder_layout)

        # ── Catégorie ──
        form_layout.addWidget(QLabel("Catégorie"))
        self.category_combo = QComboBox()
        self.category_combo.addItem("Aucune", None)
        categories = self.task_service.get_all_categories()
        for cat in categories:
            self.category_combo.addItem(f"● {cat.name}", cat.id)
        form_layout.addWidget(self.category_combo)

        # ── Tags ──
        tags_group = QGroupBox("Tags")
        tags_layout = QVBoxLayout(tags_group)
        self.tag_checkboxes: list[tuple[QCheckBox, int]] = []
        all_tags = self.task_service.get_all_tags()
        if all_tags:
            for tag in all_tags:
                cb = QCheckBox(tag.name)
                self.tag_checkboxes.append((cb, tag.id))
                tags_layout.addWidget(cb)
        else:
            tags_layout.addWidget(QLabel("Aucun tag créé"))
        form_layout.addWidget(tags_group)

        form_layout.addStretch()
        scroll.setWidget(form_container)
        main_layout.addWidget(scroll, 1)

        # ── Boutons ──
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()

        cancel_btn = QPushButton("Annuler")
        cancel_btn.setProperty("cssClass", "secondary")
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(cancel_btn)

        save_btn = QPushButton("Enregistrer" if self.is_edit else "Créer")
        save_btn.clicked.connect(self._on_save)
        btn_layout.addWidget(save_btn)

        main_layout.addLayout(btn_layout)

    def _on_recurrence_changed(self, index: int):
        """Active / désactive le champ de jours personnalisés."""
        value = self.recurrence_combo.currentData()
        self.custom_days_spin.setEnabled(value == Recurrence.CUSTOM)

    def _populate_from_task(self):
        """Pré-remplit les champs en mode édition."""
        if self.task is None:
            return

        self.title_edit.setText(self.task.title)
        self.desc_edit.setText(self.task.description or "")

        # Priorité
        idx = self.priority_combo.findData(self.task.priority)
        if idx >= 0:
            self.priority_combo.setCurrentIndex(idx)

        # Statut
        idx = self.status_combo.findData(self.task.status)
        if idx >= 0:
            self.status_combo.setCurrentIndex(idx)

        # Dates
        if self.task.start_datetime:
            self.start_dt.setDateTime(QDateTime(self.task.start_datetime))
        if self.task.end_datetime:
            self.end_dt.setDateTime(QDateTime(self.task.end_datetime))

        # Récurrence
        idx = self.recurrence_combo.findData(self.task.recurrence)
        if idx >= 0:
            self.recurrence_combo.setCurrentIndex(idx)
        if self.task.custom_recurrence_days:
            self.custom_days_spin.setValue(self.task.custom_recurrence_days)

        # Rappel
        if self.task.reminder_minutes_before:
            self.reminder_spin.setValue(self.task.reminder_minutes_before)

        # Catégorie
        if self.task.category_id:
            idx = self.category_combo.findData(self.task.category_id)
            if idx >= 0:
                self.category_combo.setCurrentIndex(idx)

        # Tags
        task_tag_ids = {t.id for t in (self.task.tags or [])}
        for cb, tag_id in self.tag_checkboxes:
            cb.setChecked(tag_id in task_tag_ids)

    def _on_save(self):
        """Valide et enregistre la tâche."""
        title = self.title_edit.text().strip()
        if not title:
            QMessageBox.warning(self, "Erreur", "Le titre est obligatoire.")
            self.title_edit.setFocus()
            return

        # Collecter les données
        data = {
            "title": title,
            "description": self.desc_edit.toPlainText().strip(),
            "priority": self.priority_combo.currentData(),
            "status": self.status_combo.currentData(),
            "start_datetime": self.start_dt.dateTime().toPyDateTime(),
            "end_datetime": self.end_dt.dateTime().toPyDateTime(),
            "recurrence": self.recurrence_combo.currentData(),
            "custom_recurrence_days": self.custom_days_spin.value(),
            "reminder_minutes_before": self.reminder_spin.value(),
            "category_id": self.category_combo.currentData(),
            "tag_ids": [tid for cb, tid in self.tag_checkboxes if cb.isChecked()],
        }

        try:
            if self.is_edit:
                self.result_task = self.task_service.update_task(self.task.id, **data)
            else:
                self.result_task = self.task_service.create_task(**data)
            self.accept()
        except Exception as e:
            QMessageBox.critical(self, "Erreur", f"Impossible d'enregistrer :\n{e}")
