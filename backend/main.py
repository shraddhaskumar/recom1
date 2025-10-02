from fastapi import FastAPI, HTTPException, Form
from sqlalchemy.orm import Session
from .database import SessionLocal, engine
from .models import Base, User, Feedback
from .schemas import UserRegister, QueryPayload, FeedbackRequest
from .auth import get_user, get_password_hash, authenticate_user
from .settings import get_settings
from .routes.recommendations import router as rec_router
from .routes.users import router as users_router
from .routes.feedback import router as feedback_router
from recom.backend.routes.history import router as history_router
from datetime import datetime

app = FastAPI(title="Wellness CRS with KG + DCL")

# Create tables
Base.metadata.create_all(bind=engine)

# Core endpoints
@app.post("/register")
def register_user(user: UserRegister):
    db = SessionLocal()
    if get_user(db, user.username):
        db.close()
        raise HTTPException(status_code=400, detail="Username already registered")
    hashed_pw = get_password_hash(user.password)
    new_user = User(username=user.username, password=hashed_pw)
    db.add(new_user)
    db.commit()
    db.close()
    return {"message": "User registered successfully"}

@app.post("/login")
def login(username: str = Form(...), password: str = Form(...)):
    db = SessionLocal()
    user = authenticate_user(db, username, password)
    db.close()
    if not user:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    return {
        "username": user.username,
        "email": user.email,
        "preferences_collected": user.preferences_collected
    }

@app.post("/query")
def handle_query(payload: QueryPayload):
    return {
        "thread_id": payload.thread_id or "default-thread",
        "response": f"Echo: {payload.query}"
    }

@app.get("/chat-history")
def chat_history():
    return {
        "username": "guest",
        "history": [
            {"query": "I feel tired", "response": "Try a short walk"},
            {"query": "I'm stressed", "response": "Consider breathing exercises"}
        ]
    }

@app.get("/health")
def health():
    s = get_settings()
    return {
        "status": "ok",
        "db": "connected",
        "features": {
            "openai": bool(s.OPENAI_API_KEY),
            "pinecone": bool(s.PINECONE_API_KEY and s.PINECONE_REGION),
            "youtube": bool(s.YOUTUBE_API_KEY),
        }
    }

# Routers
app.include_router(rec_router)
app.include_router(users_router)
app.include_router(feedback_router)
app.include_router(history_router)