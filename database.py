from sqlalchemy import create_engine, Column, Integer, String, DateTime, Boolean, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime

from config import DATABASE_URL

engine = create_engine(DATABASE_URL)
Base = declarative_base()
Session = sessionmaker(bind=engine)


class Participant(Base):
    __tablename__ = 'participants'

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, unique=True)
    username = Column(String)

    full_name = Column(String)
    birth_date = Column(String)
    phone = Column(String)
    email = Column(String)
    city = Column(String)
    work_place = Column(String)
    experience = Column(Text)

    purpose = Column(String)
    expectations = Column(Text)

    source = Column(String)
    source_other = Column(String, nullable=True)

    consent = Column(Boolean, default=False)

    registered_at = Column(DateTime, default=datetime.now)
    last_activity = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    language = Column(String, default='ru')

    status = Column(String, default='pending')
    reviewed_at = Column(DateTime, nullable=True)
    reviewed_by = Column(Integer, nullable=True)


class Activity(Base):
    __tablename__ = 'activities'

    id = Column(Integer, primary_key=True)
    participant_id = Column(Integer)
    action = Column(String)
    timestamp = Column(DateTime, default=datetime.now)



Base.metadata.create_all(engine)
print("✅ База данных инициализирована")