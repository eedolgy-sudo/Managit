from sqlalchemy.orm import Session
from .database_models import Base, TaskDB, UserDB
from sqlalchemy import create_engine, select, event, update

engine = create_engine('sqlite:///managit_database.db', echo=True)


@event.listens_for(engine, "connect")
def enable_foreign_keys(dbapi_connection, connection_record):
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()


def create_tables():
    Base.metadata.create_all(engine)


def drop_tables(tables_list):
    Base.metadata.drop_all(
        engine,
        tables=[table.__table__ for table in tables_list]
    )


def db_add_data(input_data: list):
    with Session(engine) as session:
        with session.begin():
            session.add_all(input_data)


'''def select_notifications_for_task(task_id):
    with Session(engine) as session:
        stmt = select(Notification).where(Notification.task_id == task_id)
        return session.scalars(stmt).all()'''