"""Constantes et énumérations pour l'application TaskManager."""

from enum import Enum


class Status(str, Enum):
    """Statut d'une tâche."""
    A_FAIRE = "À faire"
    EN_COURS = "En cours"
    TERMINE = "Terminé"


class Priority(str, Enum):
    """Niveau de priorité d'une tâche."""
    HAUTE = "Haute"
    MOYENNE = "Moyenne"
    BASSE = "Basse"


class Recurrence(str, Enum):
    """Type de récurrence pour une tâche."""
    NONE = "Aucune"
    DAILY = "Quotidien"
    WEEKLY = "Hebdomadaire"
    MONTHLY = "Mensuel"
    CUSTOM = "Personnalisé"


# Couleurs associées aux priorités
PRIORITY_COLORS = {
    Priority.HAUTE: "#E74C3C",
    Priority.MOYENNE: "#F39C12",
    Priority.BASSE: "#27AE60",
}

# Couleurs associées aux colonnes Kanban
STATUS_COLORS = {
    Status.A_FAIRE: "#3498DB",
    Status.EN_COURS: "#F39C12",
    Status.TERMINE: "#27AE60",
}

# Couleurs de catégories par défaut
DEFAULT_CATEGORY_COLORS = [
    "#3498DB", "#E74C3C", "#2ECC71", "#9B59B6",
    "#F39C12", "#1ABC9C", "#E67E22", "#34495E",
]

# Nom de l'application
APP_NAME = "TaskManager"
APP_VERSION = "1.0.0"

# Intervalle de vérification des rappels (en secondes)
REMINDER_CHECK_INTERVAL = 30
