"""Service de gestion des tâches récurrentes."""

from datetime import datetime
from typing import Optional
from database.db import get_session
from database.models import Task
from utils.constants import Status, Recurrence
from utils.helpers import compute_next_occurrence


class RecurrenceService:
    """Gère la création automatique des prochaines occurrences de tâches récurrentes."""

    def generate_next_occurrence(self, task: Task) -> Optional[Task]:
        """
        Quand une tâche récurrente est marquée Terminé,
        crée automatiquement la prochaine occurrence.
        """
        if task.recurrence == Recurrence.NONE:
            return None

        session = get_session()
        try:
            # Calculer les nouvelles dates
            new_start = None
            new_end = None

            if task.start_datetime:
                new_start = compute_next_occurrence(
                    task.start_datetime,
                    task.recurrence,
                    task.custom_recurrence_days or 1,
                )
            if task.end_datetime:
                new_end = compute_next_occurrence(
                    task.end_datetime,
                    task.recurrence,
                    task.custom_recurrence_days or 1,
                )

            # Créer la nouvelle tâche
            new_task = Task(
                title=task.title,
                description=task.description,
                status=Status.A_FAIRE,
                priority=task.priority,
                start_datetime=new_start,
                end_datetime=new_end,
                recurrence=task.recurrence,
                custom_recurrence_days=task.custom_recurrence_days,
                reminder_minutes_before=task.reminder_minutes_before,
                category_id=task.category_id,
                parent_task_id=task.id,
                created_at=datetime.now(),
                updated_at=datetime.now(),
            )

            # Copier les tags
            original = session.query(Task).get(task.id)
            if original and original.tags:
                new_task.tags = list(original.tags)

            session.add(new_task)
            session.commit()
            session.refresh(new_task)
            return new_task
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    def check_and_generate_recurring(self) -> list[Task]:
        """
        Vérifie au démarrage si des tâches récurrentes terminées
        n'ont pas de prochaine occurrence et les crée.
        """
        session = get_session()
        created_tasks = []
        try:
            # Trouver les tâches récurrentes terminées sans enfant actif
            recurring_done = (
                session.query(Task)
                .filter(
                    Task.recurrence != Recurrence.NONE,
                    Task.status == Status.TERMINE,
                )
                .all()
            )

            for task in recurring_done:
                # Vérifier s'il existe déjà une tâche enfant non terminée
                existing_child = (
                    session.query(Task)
                    .filter(
                        Task.parent_task_id == task.id,
                        Task.status != Status.TERMINE,
                    )
                    .first()
                )
                if existing_child is None:
                    new_task = self.generate_next_occurrence(task)
                    if new_task:
                        created_tasks.append(new_task)

            return created_tasks
        finally:
            session.close()
