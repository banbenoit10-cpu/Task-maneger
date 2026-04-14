"""Fonctions utilitaires pour l'application TaskManager."""

from datetime import datetime, timedelta
from utils.constants import Recurrence


def format_datetime(dt: datetime | None) -> str:
    """Formate une datetime pour l'affichage."""
    if dt is None:
        return ""
    now = datetime.now()
    if dt.date() == now.date():
        return f"Aujourd'hui {dt.strftime('%H:%M')}"
    elif dt.date() == (now + timedelta(days=1)).date():
        return f"Demain {dt.strftime('%H:%M')}"
    elif dt.date() == (now - timedelta(days=1)).date():
        return f"Hier {dt.strftime('%H:%M')}"
    else:
        return dt.strftime("%d/%m/%Y %H:%M")


def format_date(dt: datetime | None) -> str:
    """Formate une date seule."""
    if dt is None:
        return ""
    return dt.strftime("%d/%m/%Y")


def compute_next_occurrence(current_date: datetime, recurrence: str, custom_days: int = 1) -> datetime:
    """Calcule la prochaine occurrence d'une tâche récurrente."""
    if recurrence == Recurrence.DAILY:
        return current_date + timedelta(days=1)
    elif recurrence == Recurrence.WEEKLY:
        return current_date + timedelta(weeks=1)
    elif recurrence == Recurrence.MONTHLY:
        month = current_date.month + 1
        year = current_date.year
        if month > 12:
            month = 1
            year += 1
        day = min(current_date.day, 28)  # Sécurité pour les mois courts
        return current_date.replace(year=year, month=month, day=day)
    elif recurrence == Recurrence.CUSTOM:
        return current_date + timedelta(days=custom_days)
    return current_date


def is_overdue(end_datetime: datetime | None) -> bool:
    """Vérifie si une tâche est en retard."""
    if end_datetime is None:
        return False
    return datetime.now() > end_datetime


def get_time_remaining(end_datetime: datetime | None) -> str:
    """Retourne le temps restant avant l'échéance sous forme lisible."""
    if end_datetime is None:
        return ""
    delta = end_datetime - datetime.now()
    if delta.total_seconds() < 0:
        return "En retard"
    days = delta.days
    hours = delta.seconds // 3600
    if days > 0:
        return f"{days}j {hours}h"
    elif hours > 0:
        minutes = (delta.seconds % 3600) // 60
        return f"{hours}h {minutes}min"
    else:
        minutes = delta.seconds // 60
        return f"{minutes}min"
