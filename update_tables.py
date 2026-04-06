from database import engine, Base, Session
from tasks.models import Task, TaskSubmission, ParticipantScore
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def create_tables():
    try:
        Base.metadata.create_all(engine, tables=[
            Task.__table__,
            TaskSubmission.__table__,
            ParticipantScore.__table__
        ])
        logger.info("✅ Таблицы для заданий успешно созданы")
    except Exception as e:
        logger.error(f"❌ Ошибка создания таблиц: {e}")

if __name__ == "__main__":
    create_tables()