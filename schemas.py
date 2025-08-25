from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime

# --------------------------
# College/Admin Schemas
# --------------------------
class CollegeCreate(BaseModel):
    name: str
    state: str
    district: str
    email: EmailStr
    password: str

class CollegeLogin(BaseModel):
    college_id: str
    password: str

class CollegeOut(BaseModel):
    id: int
    college_id: str
    name: str
    state: str
    district: str
    email: EmailStr
    created_at: datetime

    class Config:
        from_attributes = True

# --------------------------
# Promo Code Schemas
# --------------------------
class PromoCreate(BaseModel):
    hours_valid: Optional[int] = 24

class PromoOut(BaseModel):
    id: int
    code: str
    expires_at: str
    is_active: bool
    college_id: int

    class Config:
        from_attributes = True

# --------------------------
# Teacher Schemas
# --------------------------
class TeacherSignup(BaseModel):
    college_id: str
    promo_code: str
    department: str
    teacher_id: Optional[str] = None
    name: str
    email: EmailStr
    password: str

class TeacherLogin(BaseModel):
    teacher_id: str
    password: str

class TeacherOut(BaseModel):
    id: int
    teacher_id: str
    name: str
    department: str
    email: EmailStr
    college_id: int
    created_at: datetime

    class Config:
        from_attributes = True

# --------------------------
# Student Schemas
# --------------------------
class StudentSignup(BaseModel):
    college_id: str
    name: str
    register_number: str
    year: int
    department: str
    password: str

class StudentLogin(BaseModel):
    college_id: str
    register_number: str
    password: str

class StudentOut(BaseModel):
    id: int
    register_number: str
    name: str
    department: str
    year: int
    approved: bool
    college_id: int
    created_at: datetime

    class Config:
        from_attributes = True

class StudentApprove(BaseModel):
    register_number: str
    approved: bool

# --------------------------
# General Details Schemas
# --------------------------
class GeneralDetailCreate(BaseModel):
    title: str
    description: str
    type: str  # "event", "general", "lostfound"

class GeneralDetailUpdate(BaseModel):
    title: str
    description: str

class GeneralDetailOut(BaseModel):
    id: int
    title: str
    description: str
    type: str
    college_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

# --------------------------
# College Timing Schemas
# --------------------------
class TimingCreate(BaseModel):
    day: str
    start_time: str
    end_time: str
    description: Optional[str] = None
    college_id: Optional[int] = None  # Will be auto-set by admin

class TimingOut(BaseModel):
    id: int
    day: str
    start_time: str
    end_time: str
    description: Optional[str]
    college_id: int
    created_at: datetime

    class Config:
        from_attributes = True

# --------------------------
# Lost & Found Schemas
# --------------------------
class LostFoundCreate(BaseModel):
    title: str
    description: str
    type: str  # "lost" or "found"
    contact_info: Optional[str] = None
    college_id: int

class LostFoundOut(BaseModel):
    id: int
    title: str
    description: str
    type: str
    contact_info: Optional[str]
    college_id: int
    posted_by_type: str
    posted_by_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

# --------------------------
# Notice Schemas
# --------------------------
class NoticeCreate(BaseModel):
    title: str
    body: str
    category: Optional[str] = "general"
    college_id: Optional[int] = None  # Will be auto-set

class NoticeOut(BaseModel):
    id: int
    title: str
    description: str
    category: str
    teacher_id: Optional[int]
    college_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

# --------------------------
# Assignment Schemas
# --------------------------
class AssignmentCreate(BaseModel):
    title: str
    description: str
    due_date: str
    department: str
    college_id: Optional[int] = None  # Will be auto-set

class AssignmentOut(BaseModel):
    id: int
    title: str
    description: str
    due_date: str
    department: str
    teacher_id: int
    college_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

# --------------------------
# Exam Schemas
# --------------------------
class ExamCreate(BaseModel):
    subject: str
    exam_date: str
    exam_time: str
    department: str
    college_id: Optional[int] = None  # Will be auto-set

class ExamOut(BaseModel):
    id: int
    subject: str
    exam_date: str
    exam_time: str
    department: str
    teacher_id: int
    college_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

# --------------------------
# Response Schemas for API
# --------------------------
class LoginResponse(BaseModel):
    access_token: str
    token_type: str
    user_type: str
    college_id: Optional[str] = None
    college_name: Optional[str] = None
    teacher_id: Optional[str] = None
    register_number: Optional[str] = None
    department: Optional[str] = None

class MessageResponse(BaseModel):
    message: str

class HealthResponse(BaseModel):
    status: str
    message: str
