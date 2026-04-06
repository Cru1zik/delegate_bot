from database import engine, Participant
from sqlalchemy import text, inspect


def add_moderation_columns():
    inspector = inspect(engine)
    columns = [col['name'] for col in inspector.get_columns('participants')]

    with engine.connect() as conn:
        if 'status' not in columns:
            conn.execute(text("ALTER TABLE participants ADD COLUMN status VARCHAR DEFAULT 'pending'"))
            print("✅ Добавлена колонка status")

        if 'reviewed_at' not in columns:
            conn.execute(text("ALTER TABLE participants ADD COLUMN reviewed_at DATETIME"))
            print("✅ Добавлена колонка reviewed_at")

        if 'reviewed_by' not in columns:
            conn.execute(text("ALTER TABLE participants ADD COLUMN reviewed_by INTEGER"))
            print("✅ Добавлена колонка reviewed_by")

        conn.commit()


if __name__ == "__main__":
    add_moderation_columns()