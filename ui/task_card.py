"""Widget carte de tâche pour le Kanban."""

from PyQt6.QtWidgets import (
    QFrame, QVBoxLayout, QHBoxLayout, QLabel, QMenu, QSizePolicy
)
from PyQt6.QtCore import Qt, pyqtSignal, QMimeData, QPoint
from PyQt6.QtGui import QFont, QDrag, QMouseEvent, QColor, QPainter

from database.models import Task
from utils.constants import PRIORITY_COLORS, Priority, Recurrence, Status
from utils.helpers import format_datetime, is_overdue


class TaskCard(QFrame):
    """Widget représentant une tâche sous forme de carte dans le Kanban."""

    double_clicked = pyqtSignal(int)   # task_id
    delete_requested = pyqtSignal(int)  # task_id
    status_changed = pyqtSignal(int, str)  # task_id, new_status

    def __init__(self, task: Task, parent=None):
        super().__init__(parent)
        self.task = task
        self.task_id = task.id
        self._drag_start_pos: QPoint | None = None

        self.setFrameShape(QFrame.Shape.StyledPanel)
        self.setCursor(Qt.CursorShape.OpenHandCursor)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)
        self.setMinimumHeight(80)
        self.setMaximumHeight(180)
        self.setAcceptDrops(False)

        self._apply_card_style()
        self._build_ui()

    def _apply_card_style(self):
        """Applique le style de la carte."""
        priority_color = PRIORITY_COLORS.get(
            Priority(self.task.priority) if self.task.priority in [p.value for p in Priority] else Priority.MOYENNE,
            "#BDC3C7"
        )
        overdue = is_overdue(self.task.end_datetime) and self.task.status != Status.TERMINE
        border_color = "#E74C3C" if overdue else "#E8E8E8"

        self.setStyleSheet(f"""
            TaskCard {{
                background-color: #FFFFFF;
                border: 1px solid {border_color};
                border-left: 4px solid {priority_color};
                border-radius: 8px;
                padding: 0px;
                margin: 4px 2px;
            }}
            TaskCard:hover {{
                border-color: #3498DB;
                background-color: #FAFCFE;
            }}
        """)

    def _build_ui(self):
        """Construit le contenu de la carte."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 10, 12, 10)
        layout.setSpacing(6)

        # ── Ligne du haut : Titre + priorité ──
        top_row = QHBoxLayout()
        self.title_label = QLabel(self.task.title)
        title_font = QFont("Segoe UI", 12, QFont.Weight.Bold)
        self.title_label.setFont(title_font)
        self.title_label.setWordWrap(True)
        self.title_label.setStyleSheet("color: #2C3E50; background: transparent; border: none;")
        top_row.addWidget(self.title_label, 1)

        # Badge priorité
        priority_color = PRIORITY_COLORS.get(
            Priority(self.task.priority) if self.task.priority in [p.value for p in Priority] else Priority.MOYENNE,
            "#BDC3C7"
        )
        priority_label = QLabel(self.task.priority)
        priority_label.setFixedHeight(22)
        priority_label.setStyleSheet(f"""
            background-color: {priority_color};
            color: white;
            border-radius: 4px;
            padding: 2px 8px;
            font-size: 10px;
            font-weight: bold;
            border: none;
        """)
        top_row.addWidget(priority_label)
        layout.addLayout(top_row)

        # ── Catégorie ──
        if self.task.category:
            cat_label = QLabel(f"● {self.task.category.name}")
            cat_color = self.task.category.color or "#3498DB"
            cat_label.setStyleSheet(f"""
                color: {cat_color};
                font-size: 11px;
                font-weight: 600;
                background: transparent;
                border: none;
            """)
            layout.addWidget(cat_label)

        # ── Date ──
        date_parts = []
        if self.task.start_datetime:
            date_parts.append(f"▶ {format_datetime(self.task.start_datetime)}")
        if self.task.end_datetime:
            date_parts.append(f"◼ {format_datetime(self.task.end_datetime)}")
        if date_parts:
            date_label = QLabel("  —  ".join(date_parts))
            overdue = is_overdue(self.task.end_datetime) and self.task.status != Status.TERMINE
            color = "#E74C3C" if overdue else "#7F8C8D"
            date_label.setStyleSheet(f"color: {color}; font-size: 11px; background: transparent; border: none;")
            layout.addWidget(date_label)

        # ── Tags + récurrence ──
        bottom_row = QHBoxLayout()
        if self.task.tags:
            for tag in self.task.tags[:3]:  # Max 3 tags affichés
                tag_label = QLabel(tag.name)
                tag_label.setStyleSheet("""
                    background-color: #EBF5FB;
                    color: #2980B9;
                    border-radius: 3px;
                    padding: 1px 6px;
                    font-size: 10px;
                    border: none;
                """)
                bottom_row.addWidget(tag_label)

        if self.task.recurrence and self.task.recurrence != Recurrence.NONE:
            rec_label = QLabel(f"🔄 {self.task.recurrence}")
            rec_label.setStyleSheet("color: #8E44AD; font-size: 10px; background: transparent; border: none;")
            bottom_row.addWidget(rec_label)

        bottom_row.addStretch()
        layout.addLayout(bottom_row)

    def update_task(self, task: Task):
        """Met à jour les données de la carte."""
        self.task = task
        self.task_id = task.id
        # Recréer le contenu
        while self.layout().count():
            child = self.layout().takeAt(0)
            if child.widget():
                child.widget().deleteLater()
            elif child.layout():
                self._clear_layout(child.layout())
        self._apply_card_style()
        self._build_ui()

    def _clear_layout(self, layout):
        """Supprime récursivement le contenu d'un layout."""
        while layout.count():
            child = layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()
            elif child.layout():
                self._clear_layout(child.layout())

    # ── Drag & Drop ──────────────────────────────────────────

    def mousePressEvent(self, event: QMouseEvent):
        if event.button() == Qt.MouseButton.LeftButton:
            self._drag_start_pos = event.pos()
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event: QMouseEvent):
        if self._drag_start_pos is None:
            return
        if (event.pos() - self._drag_start_pos).manhattanLength() < 20:
            return

        drag = QDrag(self)
        mime_data = QMimeData()
        mime_data.setText(str(self.task_id))
        drag.setMimeData(mime_data)

        self.setCursor(Qt.CursorShape.ClosedHandCursor)
        drag.exec(Qt.DropAction.MoveAction)
        self.setCursor(Qt.CursorShape.OpenHandCursor)

    def mouseReleaseEvent(self, event: QMouseEvent):
        self._drag_start_pos = None
        super().mouseReleaseEvent(event)

    def mouseDoubleClickEvent(self, event: QMouseEvent):
        """Double-clic pour éditer."""
        self.double_clicked.emit(self.task_id)

    # ── Menu contextuel ──────────────────────────────────────

    def contextMenuEvent(self, event):
        menu = QMenu(self)

        edit_action = menu.addAction("✏️ Modifier")
        menu.addSeparator()

        # Actions de changement de statut
        status_actions = {}
        for s in Status:
            if s.value != self.task.status:
                action = menu.addAction(f"→ {s.value}")
                status_actions[action] = s.value

        menu.addSeparator()
        delete_action = menu.addAction("🗑️ Supprimer")

        action = menu.exec(event.globalPos())
        if action == edit_action:
            self.double_clicked.emit(self.task_id)
        elif action == delete_action:
            self.delete_requested.emit(self.task_id)
        elif action in status_actions:
            self.status_changed.emit(self.task_id, status_actions[action])
