import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import cv2
import numpy as np
from datetime import datetime

# Database imports
from sqlalchemy import create_engine, Column, Integer, String, ForeignKey, Float, DateTime, text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session, relationship

from backend.smart_engagement import process_frame

# ==================== DATABASE SETUP ====================
DATABASE_URL = "sqlite:///./velox.db"

engine_db = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(bind=engine_db, autoflush=False)
Base = declarative_base()

# ==================== DATABASE MODELS ====================
class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    role = Column(String)
    full_name = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)
    created_classes = relationship("Classroom", back_populates="teacher")
    enrollments = relationship("Enrollment", back_populates="student")


class Classroom(Base):
    __tablename__ = "classrooms"
    id = Column(Integer, primary_key=True)
    name = Column(String)
    code = Column(String, unique=True)
    teacher_id = Column(Integer, ForeignKey("users.id"))
    active_meeting_link = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)
    teacher = relationship("User", back_populates="created_classes")
    enrollments = relationship("Enrollment", back_populates="classroom")


class Enrollment(Base):
    __tablename__ = "enrollments"
    id = Column(Integer, primary_key=True)
    student_id = Column(Integer, ForeignKey("users.id"))
    classroom_id = Column(Integer, ForeignKey("classrooms.id"))
    joined_at = Column(DateTime, default=datetime.utcnow)
    student = relationship("User", back_populates="enrollments")
    classroom = relationship("Classroom", back_populates="enrollments")


class SessionLog(Base):
    __tablename__ = "session_logs"
    id = Column(Integer, primary_key=True)
    classroom_id = Column(Integer)
    student_id = Column(Integer)
    participant_name = Column(String, nullable=True)
    engagement_score = Column(Float)
    timestamp = Column(DateTime, default=datetime.utcnow)


# ==================== DATABASE INITIALIZATION ====================
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Create tables
    Base.metadata.create_all(bind=engine_db)
    print("✓ Database tables created/verified")
    yield
    # Shutdown
    print("✓ Application shutting down")


app = FastAPI(lifespan=lifespan)

# ==================== CORS MIDDLEWARE ====================
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins (configure for production)
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==================== ROUTES ====================
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "ok", "database": "connected"}


@app.post("/predict")
async def predict(file: UploadFile = File(...)):
    """Predict engagement from image"""
    try:
        contents = await file.read()
        nparr = np.frombuffer(contents, np.uint8)
        frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        if frame is None:
            return {"error": "Invalid image"}
        
        result = process_frame(frame)
        return result
    except Exception as e:
        return {"error": str(e)}
