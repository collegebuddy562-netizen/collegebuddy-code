from sqlalchemy import Column, Integer, String, ForeignKey, Boolean, Text, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime
from database import Base

# College (Admin)
class College(Base):
    __tablename__ = "colleges"

    id = Column(Integer, primary_key=True, index=True)
    college_id = Column(String, unique=True, index=True, nullable=False)  # Auto-generated unique ID
    name = Column(String, nullable=False)
    state = Column(String, nullable=False)
    district = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    password = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    teachers = relationship("Teacher", back_populates="college", cascade="all, delete-orphan")
    students = relationship("Student", back_populates="college", cascade="all, delete-orphan")
    promocodes = relationship("PromoCode", back_populates="college", cascade="all, delete-orphan")
    notices = relationship("Notice", back_populates="college", cascade="all, delete-orphan")
    assignments = relationship("Assignment", back_populates="college", cascade="all, delete-orphan")
    exams = relationship("ExamTimetable", back_populates="college", cascade="all, delete-orphan")
    general_details = relationship("GeneralDetail", back_populates="college", cascade="all, delete-orphan")
    timings = relationship("CollegeTiming", back_populates="college", cascade="all, delete-orphan")
    lostfound = relationship("LostFound", back_populates="college", cascade="all, delete-orphan")

# Teacher
class Teacher(Base):
    __tablename__ = "teachers"

    id = Column(Integer, primary_key=True, index=True)
    teacher_id = Column(String, unique=True, index=True, nullable=False)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, nullable=False)
    department = Column(String, nullable=False)
    password = Column(String, nullable=False)
    college_id = Column(Integer, ForeignKey("colleges.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    college = relationship("College", back_populates="teachers")
    notices = relationship("Notice", back_populates="teacher", cascade="all, delete-orphan")
    assignments = relationship("Assignment", back_populates="teacher", cascade="all, delete-orphan")
    exams = relationship("ExamTimetable", back_populates="teacher", cascade="all, delete-orphan")

# Student
class Student(Base):
    __tablename__ = "students"

    id = Column(Integer, primary_key=True, index=True)
    register_number = Column(String, unique=True, index=True, nullable=False)
    name = Column(String, nullable=False)
    year = Column(Integer, nullable=False)
    department = Column(String, nullable=False)
    password = Column(String, nullable=False)
    approved = Column(Boolean, default=False)
    college_id = Column(Integer, ForeignKey("colleges.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    college = relationship("College", back_populates="students")

# Promo Codes
class PromoCode(Base):
    __tablename__ = "promocodes"

    id = Column(Integer, primary_key=True, index=True)
    code = Column(String, unique=True, index=True, nullable=False)
    college_id = Column(Integer, ForeignKey("colleges.id"), nullable=False)
    expires_at = Column(DateTime, nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    college = relationship("College", back_populates="promocodes")

# General Details (Events, General Notices, Lost & Found, College Timings)
class GeneralDetail(Base):
    __tablename__ = "general_details"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    description = Column(Text, nullable=False)
    type = Column(String, nullable=False)  # "event", "general", "lostfound"
    college_id = Column(Integer, ForeignKey("colleges.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    college = relationship("College", back_populates="general_details")

# College Timings (separate table for better management)
class CollegeTiming(Base):
    __tablename__ = "college_timings"

    id = Column(Integer, primary_key=True, index=True)
    day = Column(String, nullable=False)  # Monday, Tuesday, etc.
    start_time = Column(String, nullable=False)
    end_time = Column(String, nullable=False)
    description = Column(String, nullable=True)  # Optional description
    college_id = Column(Integer, ForeignKey("colleges.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    college = relationship("College", back_populates="timings")

# Lost & Found (separate table for better management)
class LostFound(Base):
    __tablename__ = "lost_found"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    description = Column(Text, nullable=False)
    type = Column(String, nullable=False)  # "lost" or "found"
    contact_info = Column(String, nullable=True)
    college_id = Column(Integer, ForeignKey("colleges.id"), nullable=False)
    posted_by_type = Column(String, nullable=False)  # "admin", "teacher", "student"
    posted_by_id = Column(Integer, nullable=False)  # ID of who posted
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    college = relationship("College", back_populates="lostfound")

# Teacher-created items
class Notice(Base):
    __tablename__ = "notices"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    description = Column(Text, nullable=False)
    category = Column(String, default="general")  # general, urgent, department
    teacher_id = Column(Integer, ForeignKey("teachers.id"), nullable=True)  # Null if created by admin
    college_id = Column(Integer, ForeignKey("colleges.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    teacher = relationship("Teacher", back_populates="notices")
    college = relationship("College", back_populates="notices")

class Assignment(Base):
    __tablename__ = "assignments"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    description = Column(Text, nullable=False)
    due_date = Column(String, nullable=False)
    department = Column(String, nullable=False)
    teacher_id = Column(Integer, ForeignKey("teachers.id"), nullable=False)
    college_id = Column(Integer, ForeignKey("colleges.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    teacher = relationship("Teacher", back_populates="assignments")
    college = relationship("College", back_populates="assignments")

class ExamTimetable(Base):
    __tablename__ = "exam_timetables"

    id = Column(Integer, primary_key=True, index=True)
    subject = Column(String, nullable=False)
    exam_date = Column(String, nullable=False)
    exam_time = Column(String, nullable=False)
    department = Column(String, nullable=False)
    teacher_id = Column(Integer, ForeignKey("teachers.id"), nullable=False)
    college_id = Column(Integer, ForeignKey("colleges.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    teacher = relationship("Teacher", back_populates="exams")
    college = relationship("College", back_populates="exams")
