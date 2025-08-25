from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from passlib.context import CryptContext
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
import models, schemas
from database import get_db
from config import Settings

settings = Settings()

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/login")

def hash_password(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt

def verify_token(token: str = Depends(oauth2_scheme)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        return payload
    except JWTError:
        raise credentials_exception

# Authentication functions
def authenticate_admin(db: Session, college_id: str, password: str):
    college = db.query(models.College).filter(models.College.college_id == college_id).first()
    if not college:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid college ID or password"
        )
    if not verify_password(password, college.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid college ID or password"
        )
    return college

def authenticate_teacher(db: Session, teacher_id: str, password: str):
    teacher = db.query(models.Teacher).filter(models.Teacher.teacher_id == teacher_id).first()
    if not teacher:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid teacher ID or password"
        )
    if not verify_password(password, teacher.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid teacher ID or password"
        )
    return teacher

def authenticate_student(db: Session, college_id: str, register_number: str, password: str):
    # First get college to validate college_id
    college = db.query(models.College).filter(models.College.college_id == college_id).first()
    if not college:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid college ID"
        )
    
    student = db.query(models.Student).filter(
        models.Student.register_number == register_number,
        models.Student.college_id == college.id
    ).first()
    
    if not student:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid register number or password"
        )
    if not verify_password(password, student.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid register number or password"
        )
    if not student.approved:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Student account not yet approved by teacher"
        )
    return student

# Dependency functions for protected routes
def get_current_admin(token_data: dict = Depends(verify_token), db: Session = Depends(get_db)):
    if token_data.get("user_type") != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    admin_id = int(token_data.get("sub"))
    admin = db.query(models.College).filter(models.College.id == admin_id).first()
    if not admin:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Admin not found"
        )
    return admin

def get_current_teacher(token_data: dict = Depends(verify_token), db: Session = Depends(get_db)):
    if token_data.get("user_type") != "teacher":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Teacher access required"
        )
    teacher_id = int(token_data.get("sub"))
    teacher = db.query(models.Teacher).filter(models.Teacher.id == teacher_id).first()
    if not teacher:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Teacher not found"
        )
    return teacher

def get_current_student(token_data: dict = Depends(verify_token), db: Session = Depends(get_db)):
    if token_data.get("user_type") != "student":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Student access required"
        )
    student_id = int(token_data.get("sub"))
    student = db.query(models.Student).filter(models.Student.id == student_id).first()
    if not student:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student not found"
        )
    return student

def get_current_user(token_data: dict = Depends(verify_token), db: Session = Depends(get_db)):
    """Generic function to get current user (admin, teacher, or student)"""
    user_type = token_data.get("user_type")
    user_id = int(token_data.get("sub"))
    
    if user_type == "admin":
        return db.query(models.College).filter(models.College.id == user_id).first()
    elif user_type == "teacher":
        return db.query(models.Teacher).filter(models.Teacher.id == user_id).first()
    elif user_type == "student":
        return db.query(models.Student).filter(models.Student.id == user_id).first()
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid user type"
        )
