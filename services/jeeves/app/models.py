import datetime
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy import VARCHAR, Column, Integer, DateTime, ForeignKey


class Base(DeclarativeBase):
    pass


class Conversation(Base):
    __tablename__ = "conversation"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    client_id = Column(VARCHAR, index=True)


class Message(Base):
    __tablename__ = "message"

    id = Column(Integer, primary_key=True, index=True)
    conversation_id = Column(ForeignKey(Conversation.id))
    content = Column(JSONB)
    timestamp = Column(
        DateTime, nullable=False, default=lambda: datetime.datetime.now(tz=datetime.UTC)
    )
