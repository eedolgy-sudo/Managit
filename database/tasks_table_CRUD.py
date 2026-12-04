from sqlalchemy.orm import Session
from .database_models import Base, TaskDB, UserDB
from sqlalchemy import create_engine, select, event, update
from .general_CRUD import engine


def db_select_tasks(user_id):
    with Session(engine) as session:
        stmt = select(TaskDB).where(TaskDB.user_id == user_id)
        return session.scalars(stmt).all()


def db_select_task(user_id, task_id):
    with Session(engine) as session:
        stmt = select(TaskDB).where(TaskDB.id == task_id,
                                    TaskDB.user_id == user_id)
        return session.scalar(stmt)


def db_update_task(user_id, task_id, changes: dict):
    with Session(engine) as session:
        with session.begin():
            stmt = select(TaskDB).where(TaskDB.id == task_id,
            TaskDB.user_id == user_id)
            record = session.scalar(stmt)

            if record is None:
                return False

            for key, value in changes.items():
                setattr(record, key, value)

            return True


def db_delete_task(user_id, task_id):
    with Session(engine) as session:
        with session.begin():
            stmt = select(TaskDB).where(TaskDB.id == task_id,
            TaskDB.user_id == user_id)

            record = session.scalar(stmt)

            if record is None:
                return False

            session.delete(record)
            return True