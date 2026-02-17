import datetime
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy import Column, Integer, DateTime


class Base(DeclarativeBase):
    pass


class ChatHistory(Base):
    __tablename__ = "chat_history"

    id = Column(Integer, primary_key=True, index=True)
    client_id = Column(Integer, nullable=False)
    conversation_id = Column(Integer, nullable=False)
    message = Column(JSONB, nullable=False)
    timestamp = Column(
        DateTime, nullable=False, default=lambda: datetime.datetime.now(tz=datetime.UTC)
    )
