"""Service de notifications / rappels pour les tâches."""

from datetime import datetime, timedelta
from apscheduler.schedulers.background import BackgroundScheduler
from database.db import get_session
from database.models import Task
from utils.constants import Status, REMINDER_CHECK_INTERVAL


class NotificationService:
    """Gère les rappels et notifications système via APScheduler."""

    def __init__(self):
        self._scheduler: BackgroundScheduler | None = None
        self._tray_icon = None  # Sera défini depuis MainWindow
        self._notified_task_ids: set[int] = set()  # Éviter les doublons

    def set_tray_icon(self, tray_icon):
        """Définit l'icône système pour afficher les notifications."""
        self._tray_icon = tray_icon

    def start(self):
        """Démarre le scheduler de vérification des rappels."""
        if self._scheduler is not None:
            return

        self._scheduler = BackgroundScheduler()
        self._scheduler.add_job(
            self._check_reminders,
            "interval",
            seconds=REMINDER_CHECK_INTERVAL,
            id="reminder_check",
            replace_existing=True,
        )
        self._scheduler.start()

    def stop(self):
        """Arrête le scheduler."""
        if self._scheduler:
            self._scheduler.shutdown(wait=False)
            self._scheduler = None

    def _check_reminders(self):
        """Vérifie les tâches nécessitant un rappel."""
        session = get_session()
        try:
            now = datetime.now()

            # Tâches avec rappel configuré, non terminées, avec date de début
            tasks = (
                session.query(Task)
                .filter(
                    Task.start_datetime.isnot(None),
                    Task.reminder_minutes_before > 0,
                    Task.status != Status.TERMINE,
                )
                .all()
            )

            for task in tasks:
                if task.id in self._notified_task_ids:
                    continue

                reminder_time = task.start_datetime - timedelta(minutes=task.reminder_minutes_before)

                if reminder_time <= now <= task.start_datetime:
                    self._send_notification(task)
                    self._notified_task_ids.add(task.id)

        except Exception as e:
            print(f"[NotificationService] Erreur lors de la vérification : {e}")
        finally:
            session.close()

    def _send_notification(self, task: Task):
        """Envoie une notification système."""
        if self._tray_icon is None:
            return

        try:
            from PyQt6.QtWidgets import QSystemTrayIcon
            title = "🔔 Rappel - TaskManager"
            message = f"{task.title}"
            if task.start_datetime:
                message += f"\nDébut : {task.start_datetime.strftime('%H:%M')}"

            self._tray_icon.showMessage(
                title,
                message,
                QSystemTrayIcon.MessageIcon.Information,
                5000,  # Durée en ms
            )
        except Exception as e:
            print(f"[NotificationService] Erreur notification : {e}")

    def clear_notified(self, task_id: int):
        """Supprime un ID de la liste des tâches déjà notifiées."""
        self._notified_task_ids.discard(task_id)

    def reset(self):
        """Réinitialise les notifications envoyées."""
        self._notified_task_ids.clear()
