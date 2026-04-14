"""Dialog de gestion des catégories et tags."""

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QTabWidget, QWidget,
    QListWidget, QListWidgetItem, QPushButton, QLineEdit,
    QLabel, QColorDialog, QMessageBox, QInputDialog
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QColor, QIcon, QPixmap

from services.task_service import TaskService
from utils.constants import DEFAULT_CATEGORY_COLORS


class CategoryManagerDialog(QDialog):
    """Dialog pour gérer les catégories et les tags."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.task_service = TaskService()
        self.setWindowTitle("Gérer les catégories et tags")
        self.setMinimumWidth(480)
        self.setMinimumHeight(450)
        self.setModal(True)

        self._build_ui()
        self._load_categories()
        self._load_tags()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(12)

        header = QLabel("Catégories & Tags")
        header.setProperty("cssClass", "title")
        header.setFont(QFont("Segoe UI", 16, QFont.Weight.Bold))
        layout.addWidget(header)

        # ── Onglets ──
        tabs = QTabWidget()

        # ── Onglet Catégories ──
        cat_tab = QWidget()
        cat_layout = QVBoxLayout(cat_tab)

        # Ajout
        add_cat_row = QHBoxLayout()
        self.cat_name_edit = QLineEdit()
        self.cat_name_edit.setPlaceholderText("Nom de la catégorie...")
        add_cat_row.addWidget(self.cat_name_edit)

        self.cat_color_btn = QPushButton("🎨 Couleur")
        self.cat_color_btn.setMaximumWidth(100)
        self._current_cat_color = DEFAULT_CATEGORY_COLORS[0]
        self.cat_color_btn.setStyleSheet(f"background-color: {self._current_cat_color}; color: white;")
        self.cat_color_btn.clicked.connect(self._pick_cat_color)
        add_cat_row.addWidget(self.cat_color_btn)

        add_cat_btn = QPushButton("+ Ajouter")
        add_cat_btn.setMaximumWidth(90)
        add_cat_btn.clicked.connect(self._add_category)
        add_cat_row.addWidget(add_cat_btn)
        cat_layout.addLayout(add_cat_row)

        self.cat_list = QListWidget()
        cat_layout.addWidget(self.cat_list, 1)

        cat_btn_row = QHBoxLayout()
        cat_btn_row.addStretch()
        edit_cat_btn = QPushButton("✏️ Modifier")
        edit_cat_btn.setProperty("cssClass", "secondary")
        edit_cat_btn.clicked.connect(self._edit_category)
        cat_btn_row.addWidget(edit_cat_btn)
        del_cat_btn = QPushButton("🗑️ Supprimer")
        del_cat_btn.setProperty("cssClass", "danger")
        del_cat_btn.clicked.connect(self._delete_category)
        cat_btn_row.addWidget(del_cat_btn)
        cat_layout.addLayout(cat_btn_row)

        tabs.addTab(cat_tab, "📁 Catégories")

        # ── Onglet Tags ──
        tag_tab = QWidget()
        tag_layout = QVBoxLayout(tag_tab)

        add_tag_row = QHBoxLayout()
        self.tag_name_edit = QLineEdit()
        self.tag_name_edit.setPlaceholderText("Nom du tag...")
        add_tag_row.addWidget(self.tag_name_edit)
        add_tag_btn = QPushButton("+ Ajouter")
        add_tag_btn.setMaximumWidth(90)
        add_tag_btn.clicked.connect(self._add_tag)
        add_tag_row.addWidget(add_tag_btn)
        tag_layout.addLayout(add_tag_row)

        self.tag_list = QListWidget()
        tag_layout.addWidget(self.tag_list, 1)

        tag_btn_row = QHBoxLayout()
        tag_btn_row.addStretch()
        edit_tag_btn = QPushButton("✏️ Modifier")
        edit_tag_btn.setProperty("cssClass", "secondary")
        edit_tag_btn.clicked.connect(self._edit_tag)
        tag_btn_row.addWidget(edit_tag_btn)
        del_tag_btn = QPushButton("🗑️ Supprimer")
        del_tag_btn.setProperty("cssClass", "danger")
        del_tag_btn.clicked.connect(self._delete_tag)
        tag_btn_row.addWidget(del_tag_btn)
        tag_layout.addLayout(tag_btn_row)

        tabs.addTab(tag_tab, "🏷️ Tags")

        layout.addWidget(tabs, 1)

        # Fermer
        close_btn = QPushButton("Fermer")
        close_btn.clicked.connect(self.accept)
        layout.addWidget(close_btn, alignment=Qt.AlignmentFlag.AlignRight)

    # ── Catégories ──────────────────────────────────────────

    def _color_icon(self, hex_color: str) -> QIcon:
        """Crée une petite icône de couleur."""
        pixmap = QPixmap(16, 16)
        pixmap.fill(QColor(hex_color))
        return QIcon(pixmap)

    def _load_categories(self):
        self.cat_list.clear()
        categories = self.task_service.get_all_categories()
        for cat in categories:
            item = QListWidgetItem(self._color_icon(cat.color), f"  {cat.name}")
            item.setData(Qt.ItemDataRole.UserRole, cat.id)
            item.setData(Qt.ItemDataRole.UserRole + 1, cat.color)
            self.cat_list.addItem(item)

    def _pick_cat_color(self):
        color = QColorDialog.getColor(QColor(self._current_cat_color), self, "Choisir une couleur")
        if color.isValid():
            self._current_cat_color = color.name()
            self.cat_color_btn.setStyleSheet(f"background-color: {self._current_cat_color}; color: white;")

    def _add_category(self):
        name = self.cat_name_edit.text().strip()
        if not name:
            QMessageBox.warning(self, "Erreur", "Le nom est obligatoire.")
            return
        try:
            self.task_service.create_category(name, self._current_cat_color)
            self.cat_name_edit.clear()
            self._load_categories()
        except Exception as e:
            QMessageBox.warning(self, "Erreur", f"Impossible de créer la catégorie :\n{e}")

    def _edit_category(self):
        item = self.cat_list.currentItem()
        if not item:
            return
        cat_id = item.data(Qt.ItemDataRole.UserRole)
        old_name = item.text().strip()
        name, ok = QInputDialog.getText(self, "Modifier", "Nouveau nom :", text=old_name)
        if ok and name.strip():
            self.task_service.update_category(cat_id, name=name.strip())
            self._load_categories()

    def _delete_category(self):
        item = self.cat_list.currentItem()
        if not item:
            return
        cat_id = item.data(Qt.ItemDataRole.UserRole)
        reply = QMessageBox.question(
            self, "Supprimer", "Supprimer cette catégorie ?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if reply == QMessageBox.StandardButton.Yes:
            self.task_service.delete_category(cat_id)
            self._load_categories()

    # ── Tags ──────────────────────────────────────────────

    def _load_tags(self):
        self.tag_list.clear()
        tags = self.task_service.get_all_tags()
        for tag in tags:
            item = QListWidgetItem(f"🏷️  {tag.name}")
            item.setData(Qt.ItemDataRole.UserRole, tag.id)
            self.tag_list.addItem(item)

    def _add_tag(self):
        name = self.tag_name_edit.text().strip()
        if not name:
            QMessageBox.warning(self, "Erreur", "Le nom est obligatoire.")
            return
        try:
            self.task_service.create_tag(name)
            self.tag_name_edit.clear()
            self._load_tags()
        except Exception as e:
            QMessageBox.warning(self, "Erreur", f"Impossible de créer le tag :\n{e}")

    def _edit_tag(self):
        item = self.tag_list.currentItem()
        if not item:
            return
        tag_id = item.data(Qt.ItemDataRole.UserRole)
        old_name = item.text().replace("🏷️", "").strip()
        name, ok = QInputDialog.getText(self, "Modifier", "Nouveau nom :", text=old_name)
        if ok and name.strip():
            self.task_service.update_tag(tag_id, name.strip())
            self._load_tags()

    def _delete_tag(self):
        item = self.tag_list.currentItem()
        if not item:
            return
        tag_id = item.data(Qt.ItemDataRole.UserRole)
        reply = QMessageBox.question(
            self, "Supprimer", "Supprimer ce tag ?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if reply == QMessageBox.StandardButton.Yes:
            self.task_service.delete_tag(tag_id)
            self._load_tags()
