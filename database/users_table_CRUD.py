from sqlalchemy.orm import Session
from .database_models import Base, UserDB
from sqlalchemy import create_engine, select, event, update
from .general_CRUD import engine


def db_select_users():
    with Session(engine) as session:
        stmt = select(UserDB)
        return session.scalars(stmt).all()


def db_select_user_data(user_id):
    with Session(engine) as session:
        stmt = select(UserDB).where(UserDB.id == user_id)
        return session.scalars(stmt).all()


def db_update_user(user_id, changes: dict):
    with Session(engine) as session:
        with session.begin():
            stmt = select(UserDB).where(UserDB.id == user_id)
            record = session.scalar(stmt)

            if record is None:
                return False

            for key, value in changes.items():
                setattr(record, key, value)

            return True


def db_delete_user(user_id):
    with Session(engine) as session:
        with session.begin():
            stmt = select(UserDB).where(UserDB.id == user_id)

            record = session.scalar(stmt)

            if record is None:
                return False

            session.delete(record)
            return True