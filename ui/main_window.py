"""Fenêtre principale de l'application TaskManager."""

from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QToolBar,
    QStatusBar, QSystemTrayIcon, QMenu, QMessageBox
)
from PyQt6.QtCore import Qt, QSize
from PyQt6.QtGui import QAction, QIcon, QFont, QPixmap, QPainter, QColor

from ui.kanban_board import KanbanBoard
from ui.filter_bar import FilterBar
from ui.task_dialog import TaskDialog
from ui.category_manager import CategoryManagerDialog
from ui.styles import LIGHT_THEME
from services.task_service import TaskService
from services.recurrence_service import RecurrenceService
from services.notification_service import NotificationService
from utils.constants import APP_NAME, APP_VERSION, Status


class MainWindow(QMainWindow):
    """Fenêtre principale avec barre d'outils, filtres et Kanban."""

    def __init__(self, notification_service: NotificationService):
        super().__init__()
        self.task_service = TaskService()
        self.recurrence_service = RecurrenceService()
        self.notification_service = notification_service

        self.setWindowTitle(f"{APP_NAME} v{APP_VERSION}")
        self.setMinimumSize(1100, 700)
        self.resize(1300, 800)

        # Appliquer le thème
        self.setStyleSheet(LIGHT_THEME)

        # Créer l'icône de l'app
        self._app_icon = self._create_app_icon()
        self.setWindowIcon(self._app_icon)

        # Vérifier les tâches récurrentes au démarrage
        self.recurrence_service.check_and_generate_recurring()

        self._build_ui()
        self._setup_tray_icon()
        self._update_status_bar()

    def _create_app_icon(self) -> QIcon:
        """Crée une icône simple pour l'application."""
        pixmap = QPixmap(64, 64)
        pixmap.fill(QColor(0, 0, 0, 0))
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setBrush(QColor("#3498DB"))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawRoundedRect(4, 4, 56, 56, 12, 12)
        painter.setPen(QColor("white"))
        font = QFont("Segoe UI", 28, QFont.Weight.Bold)
        painter.setFont(font)
        painter.drawText(pixmap.rect(), Qt.AlignmentFlag.AlignCenter, "T")
        painter.end()
        return QIcon(pixmap)

    def _build_ui(self):
        """Construit l'interface de la fenêtre principale."""
        # ── Barre d'outils ──
        toolbar = QToolBar("Actions")
        toolbar.setMovable(False)
        toolbar.setIconSize(QSize(20, 20))
        toolbar.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextOnly)

        new_task_action = QAction("＋ Nouvelle tâche", self)
        new_task_action.setShortcut("Ctrl+N")
        new_task_action.triggered.connect(self._on_new_task)
        toolbar.addAction(new_task_action)

        toolbar.addSeparator()

        cat_action = QAction("📁 Catégories & Tags", self)
        cat_action.triggered.connect(self._on_manage_categories)
        toolbar.addAction(cat_action)

        toolbar.addSeparator()

        refresh_action = QAction("🔄 Actualiser", self)
        refresh_action.setShortcut("F5")
        refresh_action.triggered.connect(self._on_refresh)
        toolbar.addAction(refresh_action)

        self.addToolBar(toolbar)

        # ── Widget central ──
        central = QWidget()
        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Barre de filtres
        self.filter_bar = FilterBar()
        self.filter_bar.reload_categories()
        self.filter_bar.filters_changed.connect(self._on_filters_changed)
        main_layout.addWidget(self.filter_bar)

        # Kanban
        self.kanban = KanbanBoard()
        self.kanban.tasks_changed.connect(self._update_status_bar)
        main_layout.addWidget(self.kanban, 1)

        self.setCentralWidget(central)

        # ── Barre de statut ──
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)

    def _setup_tray_icon(self):
        """Configure l'icône dans la barre système."""
        if not QSystemTrayIcon.isSystemTrayAvailable():
            return

        self.tray_icon = QSystemTrayIcon(self._app_icon, self)
        tray_menu = QMenu()

        show_action = tray_menu.addAction("Afficher")
        show_action.triggered.connect(self.show)
        show_action.triggered.connect(self.activateWindow)

        quit_action = tray_menu.addAction("Quitter")
        quit_action.triggered.connect(self._quit_app)

        self.tray_icon.setContextMenu(tray_menu)
        self.tray_icon.setToolTip(APP_NAME)
        self.tray_icon.activated.connect(self._on_tray_activated)
        self.tray_icon.show()

        # Connecter le service de notifications au tray icon
        self.notification_service.set_tray_icon(self.tray_icon)

    def _update_status_bar(self):
        """Met à jour la barre de statut avec le compteur de tâches."""
        counts = {}
        for status in Status:
            tasks = self.task_service.get_tasks_by_status(status.value)
            counts[status.value] = len(tasks)

        total = sum(counts.values())
        parts = [f"{s}: {c}" for s, c in counts.items()]
        self.status_bar.showMessage(f"Total : {total} tâche(s)  |  " + "  |  ".join(parts))

    # ── Actions ──────────────────────────────────────────────

    def _on_new_task(self):
        """Ouvre le dialog de création de tâche."""
        dialog = TaskDialog(self)
        if dialog.exec():
            self.kanban.refresh()
            self._update_status_bar()

    def _on_manage_categories(self):
        """Ouvre le dialog de gestion des catégories."""
        dialog = CategoryManagerDialog(self)
        dialog.exec()
        # Rafraîchir après modifications
        self.filter_bar.reload_categories()
        self.kanban.refresh()

    def _on_refresh(self):
        """Rafraîchit la vue."""
        filters = self.filter_bar.get_current_filters()
        self.kanban.refresh(filters if filters else None)
        self._update_status_bar()

    def _on_filters_changed(self, filters: dict):
        """Applique les nouveaux filtres au Kanban."""
        self.kanban.refresh(filters if filters else None)

    def _on_tray_activated(self, reason):
        """Gestion du clic sur l'icône système."""
        if reason == QSystemTrayIcon.ActivationReason.DoubleClick:
            self.show()
            self.activateWindow()

    def _quit_app(self):
        """Quitte l'application proprement."""
        self.notification_service.stop()
        if hasattr(self, "tray_icon"):
            self.tray_icon.hide()
        from PyQt6.QtWidgets import QApplication
        QApplication.quit()

    def closeEvent(self, event):
        """Minimise dans le tray au lieu de fermer."""
        if hasattr(self, "tray_icon") and self.tray_icon.isVisible():
            self.hide()
            self.tray_icon.showMessage(
                APP_NAME,
                "L'application continue en arrière-plan.\nDouble-cliquez sur l'icône pour la rouvrir.",
                QSystemTrayIcon.MessageIcon.Information,
                3000,
            )
            event.ignore()
        else:
            self.notification_service.stop()
            event.accept()
