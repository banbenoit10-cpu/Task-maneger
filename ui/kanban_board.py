"""Vue Kanban avec 3 colonnes et support drag & drop."""

from PyQt6.QtWidgets import (
    QWidget, QHBoxLayout, QVBoxLayout, QLabel, QScrollArea,
    QFrame, QSizePolicy, QMessageBox
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont, QDragEnterEvent, QDropEvent

from database.models import Task
from services.task_service import TaskService
from services.recurrence_service import RecurrenceService
from utils.constants import Status, STATUS_COLORS
from ui.task_card import TaskCard
from ui.task_dialog import TaskDialog


class KanbanColumn(QFrame):
    """Une colonne du tableau Kanban (drop target)."""

    task_dropped = pyqtSignal(int, str)  # task_id, new_status
    task_edit_requested = pyqtSignal(int)
    task_delete_requested = pyqtSignal(int)
    task_status_changed = pyqtSignal(int, str)

    def __init__(self, status: str, color: str, parent=None):
        super().__init__(parent)
        self.status = status
        self.color = color
        self.cards: list[TaskCard] = []

        self.setAcceptDrops(True)
        self.setMinimumWidth(280)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

        self.setStyleSheet(f"""
            KanbanColumn {{
                background-color: #F0F2F5;
                border: 1px solid #E0E0E0;
                border-top: 3px solid {color};
                border-radius: 10px;
            }}
        """)

        self._build_ui()

    def _build_ui(self):
        """Construit la colonne."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(8)

        # ── Header ──
        header = QHBoxLayout()
        title = QLabel(self.status)
        title_font = QFont("Segoe UI", 14, QFont.Weight.Bold)
        title.setFont(title_font)
        title.setStyleSheet(f"color: {self.color}; background: transparent; border: none;")
        header.addWidget(title)

        self.count_label = QLabel("0")
        self.count_label.setStyleSheet(f"""
            background-color: {self.color};
            color: white;
            border-radius: 10px;
            padding: 2px 8px;
            font-size: 12px;
            font-weight: bold;
            border: none;
        """)
        self.count_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.count_label.setFixedHeight(22)
        header.addWidget(self.count_label)
        header.addStretch()
        layout.addLayout(header)

        # ── Scroll area pour les cartes ──
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setFrameShape(QFrame.Shape.NoFrame)
        self.scroll_area.setStyleSheet("background: transparent; border: none;")
        self.scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        self.cards_container = QWidget()
        self.cards_container.setStyleSheet("background: transparent;")
        self.cards_layout = QVBoxLayout(self.cards_container)
        self.cards_layout.setContentsMargins(0, 0, 0, 0)
        self.cards_layout.setSpacing(6)
        self.cards_layout.addStretch()

        self.scroll_area.setWidget(self.cards_container)
        layout.addWidget(self.scroll_area, 1)

    def add_card(self, task: Task):
        """Ajoute une carte à la colonne."""
        card = TaskCard(task)
        card.double_clicked.connect(self.task_edit_requested.emit)
        card.delete_requested.connect(self.task_delete_requested.emit)
        card.status_changed.connect(self.task_status_changed.emit)
        self.cards.append(card)
        # Insérer avant le stretch
        self.cards_layout.insertWidget(self.cards_layout.count() - 1, card)
        self._update_count()

    def clear_cards(self):
        """Supprime toutes les cartes."""
        for card in self.cards:
            self.cards_layout.removeWidget(card)
            card.deleteLater()
        self.cards.clear()
        self._update_count()

    def _update_count(self):
        """Met à jour le compteur."""
        self.count_label.setText(str(len(self.cards)))

    # ── Drag & Drop ──────────────────────────────────────────

    def dragEnterEvent(self, event: QDragEnterEvent):
        if event.mimeData().hasText():
            event.acceptProposedAction()
            self.setStyleSheet(self.styleSheet().replace(
                "background-color: #F0F2F5",
                "background-color: #E8F0FE"
            ))

    def dragLeaveEvent(self, event):
        self.setStyleSheet(self.styleSheet().replace(
            "background-color: #E8F0FE",
            "background-color: #F0F2F5"
        ))

    def dropEvent(self, event: QDropEvent):
        self.setStyleSheet(self.styleSheet().replace(
            "background-color: #E8F0FE",
            "background-color: #F0F2F5"
        ))
        task_id_str = event.mimeData().text()
        try:
            task_id = int(task_id_str)
            self.task_dropped.emit(task_id, self.status)
            event.acceptProposedAction()
        except ValueError:
            event.ignore()


class KanbanBoard(QWidget):
    """Tableau Kanban avec 3 colonnes : À faire, En cours, Terminé."""

    tasks_changed = pyqtSignal()  # Émis quand les tâches sont modifiées

    def __init__(self, parent=None):
        super().__init__(parent)
        self.task_service = TaskService()
        self.recurrence_service = RecurrenceService()
        self.columns: dict[str, KanbanColumn] = {}

        self._build_ui()
        self.refresh()

    def _build_ui(self):
        """Construit les 3 colonnes."""
        layout = QHBoxLayout(self)
        layout.setContentsMargins(16, 8, 16, 8)
        layout.setSpacing(12)

        for status in Status:
            color = STATUS_COLORS.get(status, "#BDC3C7")
            column = KanbanColumn(status.value, color)
            column.task_dropped.connect(self._on_task_dropped)
            column.task_edit_requested.connect(self._on_edit_task)
            column.task_delete_requested.connect(self._on_delete_task)
            column.task_status_changed.connect(self._on_task_dropped)
            self.columns[status.value] = column
            layout.addWidget(column, 1)

    def refresh(self, filters: dict = None):
        """Recharge toutes les cartes depuis la BDD."""
        # Effacer toutes les colonnes
        for col in self.columns.values():
            col.clear_cards()

        # Charger les tâches
        if filters:
            tasks = self.task_service.get_all_tasks(**filters)
        else:
            tasks = self.task_service.get_all_tasks()

        # Distribuer dans les colonnes
        for task in tasks:
            status = task.status
            if status in self.columns:
                self.columns[status].add_card(task)

    def _on_task_dropped(self, task_id: int, new_status: str):
        """Gestion du drop : change le statut de la tâche."""
        # Récupérer la tâche actuelle
        task = self.task_service.get_task(task_id)
        if task is None:
            return

        old_status = task.status
        if old_status == new_status:
            return

        # Déplacer la tâche
        self.task_service.move_task(task_id, new_status)

        # Si marqué Terminé et récurrente, créer la prochaine occurrence
        if new_status == Status.TERMINE and task.recurrence and task.recurrence != "Aucune":
            updated_task = self.task_service.get_task(task_id)
            if updated_task:
                self.recurrence_service.generate_next_occurrence(updated_task)

        self.refresh()
        self.tasks_changed.emit()

    def _on_edit_task(self, task_id: int):
        """Ouvre le dialog d'édition pour une tâche."""
        task = self.task_service.get_task(task_id)
        if task is None:
            return

        dialog = TaskDialog(self, task=task)
        if dialog.exec():
            self.refresh()
            self.tasks_changed.emit()

    def _on_delete_task(self, task_id: int):
        """Supprime une tâche après confirmation."""
        reply = QMessageBox.question(
            self,
            "Supprimer la tâche",
            "Êtes-vous sûr de vouloir supprimer cette tâche ?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if reply == QMessageBox.StandardButton.Yes:
            self.task_service.delete_task(task_id)
            self.refresh()
            self.tasks_changed.emit()
