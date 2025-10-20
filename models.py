from sqlalchemy import (
    Column,
    Integer,
    String,
    ForeignKey,
    DateTime,
    Boolean,
    Text,
    LargeBinary,
    Float,
)
from sqlalchemy.orm import relationship
from database import Base
import datetime


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    is_active = Column(Boolean, default=True)
    events = relationship("Event", back_populates="owner")


class Event(Base):
    __tablename__ = "events"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    description = Column(String)
    owner_id = Column(Integer, ForeignKey("users.id"))
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    owner = relationship("User", back_populates="events")
    polls = relationship("Poll", back_populates="event")


class Poll(Base):
    __tablename__ = "polls"
    id = Column(Integer, primary_key=True, index=True)
    question = Column(String, nullable=False)
    event_id = Column(Integer, ForeignKey("events.id"))
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    event = relationship("Event", back_populates="polls")
    options = relationship("Option", back_populates="poll")
    votes = relationship("Vote", back_populates="poll")


class Option(Base):
    __tablename__ = "options"
    id = Column(Integer, primary_key=True, index=True)
    text = Column(String, nullable=False)
    poll_id = Column(Integer, ForeignKey("polls.id"))
    poll = relationship("Poll", back_populates="options")
    votes = relationship("Vote", back_populates="option")


class Vote(Base):
    __tablename__ = "votes"
    id = Column(Integer, primary_key=True, index=True)
    poll_id = Column(Integer, ForeignKey("polls.id"))
    option_id = Column(Integer, ForeignKey("options.id"))
    voted_at = Column(DateTime, default=datetime.datetime.utcnow)
    poll = relationship("Poll", back_populates="votes")
    option = relationship("Option", back_populates="votes")


class Photo(Base):
    __tablename__ = "photos"
    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String, nullable=False)
    original_filename = Column(String, nullable=False)
    file_path = Column(String, nullable=False)
    file_size = Column(Integer)
    content_type = Column(String)
    uploaded_at = Column(DateTime, default=datetime.datetime.utcnow)
    user_id = Column(Integer, ForeignKey("users.id"))
    face_encodings = relationship("FaceEncoding", back_populates="photo")
    user = relationship("User")


class FaceEncoding(Base):
    __tablename__ = "face_encodings"
    id = Column(Integer, primary_key=True, index=True)
    photo_id = Column(Integer, ForeignKey("photos.id"))
    encoding_data = Column(Text, nullable=False)  # JSON serialized encoding
    confidence = Column(Float)
    face_location = Column(String)  # JSON serialized coordinates
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    photo = relationship("Photo", back_populates="face_encodings")


class FaceMatch(Base):
    __tablename__ = "face_matches"
    id = Column(Integer, primary_key=True, index=True)
    photo1_id = Column(Integer, ForeignKey("photos.id"))
    photo2_id = Column(Integer, ForeignKey("photos.id"))
    similarity_score = Column(Float, nullable=False)
    is_match = Column(Boolean, default=False)
    threshold_used = Column(Float)
    matched_at = Column(DateTime, default=datetime.datetime.utcnow)
    photo1 = relationship("Photo", foreign_keys=[photo1_id])
    photo2 = relationship("Photo", foreign_keys=[photo2_id])
