from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text
from datetime import datetime
from .database import Base
from pydantic import BaseModel
from typing import Optional


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    password = Column(String)
    email = Column(String, nullable=True)

    # Hardcoded preferences stored as comma-separated strings for simplicity
    likes = Column(Text, default="yoga,breathing_exercise,gratitude_journaling,evening_walk")
    dislikes = Column(Text, default="high_intensity_interval_training,doomscrolling")

    # Flags/metadata
    preferences_collected = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class Feedback(Base):
    __tablename__ = "feedback"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, index=True)
    activity_title = Column(String)
    liked = Column(Boolean)
    timestamp = Column(DateTime, default=datetime.utcnow)

class RecommendationRequest(BaseModel):
    username: str
    top_k: int = 5
    modality: Optional[str] = None

class FeedbackRequest(BaseModel):
    username: str
    activity_title: str
    liked: bool
