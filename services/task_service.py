"""Service CRUD pour les tâches, catégories et tags."""

from datetime import datetime
from typing import Optional
from sqlalchemy.orm import Session
from database.db import get_session
from database.models import Task, Category, Tag
from utils.constants import Status, Priority, Recurrence


class TaskService:
    """Service de gestion des tâches (CRUD + filtrage)."""

    def __init__(self):
        pass

    def _get_session(self) -> Session:
        return get_session()

    # ── Tâches ──────────────────────────────────────────────

    def create_task(
        self,
        title: str,
        description: str = "",
        status: str = Status.A_FAIRE,
        priority: str = Priority.MOYENNE,
        start_datetime: Optional[datetime] = None,
        end_datetime: Optional[datetime] = None,
        recurrence: str = Recurrence.NONE,
        custom_recurrence_days: int = 0,
        reminder_minutes_before: int = 0,
        category_id: Optional[int] = None,
        tag_ids: Optional[list[int]] = None,
        parent_task_id: Optional[int] = None,
    ) -> Task:
        """Crée une nouvelle tâche."""
        session = self._get_session()
        try:
            task = Task(
                title=title,
                description=description,
                status=status,
                priority=priority,
                start_datetime=start_datetime,
                end_datetime=end_datetime,
                recurrence=recurrence,
                custom_recurrence_days=custom_recurrence_days,
                reminder_minutes_before=reminder_minutes_before,
                category_id=category_id,
                parent_task_id=parent_task_id,
                created_at=datetime.now(),
                updated_at=datetime.now(),
            )
            if tag_ids:
                tags = session.query(Tag).filter(Tag.id.in_(tag_ids)).all()
                task.tags = tags

            session.add(task)
            session.commit()
            session.refresh(task)
            return task
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    def update_task(self, task_id: int, **kwargs) -> Optional[Task]:
        """Met à jour une tâche existante."""
        session = self._get_session()
        try:
            task = session.query(Task).get(task_id)
            if task is None:
                return None

            tag_ids = kwargs.pop("tag_ids", None)

            for key, value in kwargs.items():
                if hasattr(task, key):
                    setattr(task, key, value)

            task.updated_at = datetime.now()

            if tag_ids is not None:
                tags = session.query(Tag).filter(Tag.id.in_(tag_ids)).all()
                task.tags = tags

            session.commit()
            session.refresh(task)
            return task
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    def delete_task(self, task_id: int) -> bool:
        """Supprime une tâche."""
        session = self._get_session()
        try:
            task = session.query(Task).get(task_id)
            if task is None:
                return False
            session.delete(task)
            session.commit()
            return True
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    def get_task(self, task_id: int) -> Optional[Task]:
        """Récupère une tâche par son ID."""
        session = self._get_session()
        try:
            task = session.query(Task).get(task_id)
            if task:
                # Charger les relations
                _ = task.category
                _ = task.tags
            return task
        finally:
            session.close()

    def get_tasks_by_status(self, status: str) -> list[Task]:
        """Récupère les tâches par statut."""
        session = self._get_session()
        try:
            tasks = session.query(Task).filter(Task.status == status).order_by(Task.created_at.desc()).all()
            for t in tasks:
                _ = t.category
                _ = t.tags
            return tasks
        finally:
            session.close()

    def get_all_tasks(
        self,
        priority: Optional[str] = None,
        category_id: Optional[int] = None,
        tag_id: Optional[int] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        search: Optional[str] = None,
    ) -> list[Task]:
        """Récupère toutes les tâches avec filtres optionnels."""
        session = self._get_session()
        try:
            query = session.query(Task)

            if priority:
                query = query.filter(Task.priority == priority)
            if category_id:
                query = query.filter(Task.category_id == category_id)
            if tag_id:
                query = query.filter(Task.tags.any(Tag.id == tag_id))
            if start_date:
                query = query.filter(Task.start_datetime >= start_date)
            if end_date:
                query = query.filter(Task.end_datetime <= end_date)
            if search:
                query = query.filter(
                    Task.title.ilike(f"%{search}%") | Task.description.ilike(f"%{search}%")
                )

            tasks = query.order_by(Task.created_at.desc()).all()
            for t in tasks:
                _ = t.category
                _ = t.tags
            return tasks
        finally:
            session.close()

    def move_task(self, task_id: int, new_status: str) -> Optional[Task]:
        """Déplace une tâche vers un nouveau statut (utilisé par le drag & drop)."""
        return self.update_task(task_id, status=new_status)

    def get_tasks_due_soon(self, minutes: int = 30) -> list[Task]:
        """Récupère les tâches dont l'échéance approche."""
        session = self._get_session()
        try:
            now = datetime.now()
            from datetime import timedelta
            threshold = now + timedelta(minutes=minutes)
            tasks = (
                session.query(Task)
                .filter(
                    Task.start_datetime.isnot(None),
                    Task.reminder_minutes_before > 0,
                    Task.status != Status.TERMINE,
                    Task.start_datetime <= threshold,
                    Task.start_datetime >= now,
                )
                .all()
            )
            for t in tasks:
                _ = t.category
                _ = t.tags
            return tasks
        finally:
            session.close()

    # ── Catégories ──────────────────────────────────────────

    def create_category(self, name: str, color: str = "#3498DB") -> Category:
        """Crée une nouvelle catégorie."""
        session = self._get_session()
        try:
            cat = Category(name=name, color=color)
            session.add(cat)
            session.commit()
            session.refresh(cat)
            return cat
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    def update_category(self, category_id: int, name: str = None, color: str = None) -> Optional[Category]:
        """Met à jour une catégorie."""
        session = self._get_session()
        try:
            cat = session.query(Category).get(category_id)
            if cat is None:
                return None
            if name is not None:
                cat.name = name
            if color is not None:
                cat.color = color
            session.commit()
            session.refresh(cat)
            return cat
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    def delete_category(self, category_id: int) -> bool:
        """Supprime une catégorie."""
        session = self._get_session()
        try:
            cat = session.query(Category).get(category_id)
            if cat is None:
                return False
            session.delete(cat)
            session.commit()
            return True
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    def get_all_categories(self) -> list[Category]:
        """Récupère toutes les catégories."""
        session = self._get_session()
        try:
            return session.query(Category).order_by(Category.name).all()
        finally:
            session.close()

    # ── Tags ────────────────────────────────────────────────

    def create_tag(self, name: str) -> Tag:
        """Crée un nouveau tag."""
        session = self._get_session()
        try:
            tag = Tag(name=name)
            session.add(tag)
            session.commit()
            session.refresh(tag)
            return tag
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    def update_tag(self, tag_id: int, name: str) -> Optional[Tag]:
        """Met à jour un tag."""
        session = self._get_session()
        try:
            tag = session.query(Tag).get(tag_id)
            if tag is None:
                return None
            tag.name = name
            session.commit()
            session.refresh(tag)
            return tag
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    def delete_tag(self, tag_id: int) -> bool:
        """Supprime un tag."""
        session = self._get_session()
        try:
            tag = session.query(Tag).get(tag_id)
            if tag is None:
                return False
            session.delete(tag)
            session.commit()
            return True
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    def get_all_tags(self) -> list[Tag]:
        """Récupère tous les tags."""
        session = self._get_session()
        try:
            return session.query(Tag).order_by(Tag.name).all()
        finally:
            session.close()
