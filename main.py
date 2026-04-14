"""Point d'entrée de l'application TaskManager."""

import sys
import os

# Ajouter le dossier racine au path pour les imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import Qt

from database.db import init_db
from services.notification_service import NotificationService
from services.recurrence_service import RecurrenceService
from ui.main_window import MainWindow
from ui.styles import LIGHT_THEME


def main():
    # Initialiser la base de données
    init_db()

    # Créer l'application Qt
    app = QApplication(sys.argv)
    app.setApplicationName("TaskManager")
    app.setApplicationVersion("1.0.0")
    app.setStyle("Fusion")

    # Appliquer le thème global
    app.setStyleSheet(LIGHT_THEME)

    # Démarrer le service de notifications
    notification_service = NotificationService()
    notification_service.start()

    # Vérifier les tâches récurrentes au démarrage
    recurrence_service = RecurrenceService()
    recurrence_service.check_and_generate_recurring()

    # Créer et afficher la fenêtre principale
    window = MainWindow(notification_service)
    window.show()

    # Exécuter la boucle d'événements
    exit_code = app.exec()

    # Nettoyage
    notification_service.stop()

    sys.exit(exit_code)


if __name__ == "__main__":
    main()
