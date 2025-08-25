from sqlalchemy.orm import Session
from sqlalchemy import and_
import models, schemas
from auth import hash_password
from datetime import datetime, timedelta
import uuid
import string
import random
from config import Settings

settings = Settings()

def generate_college_id():
    """Generate unique college ID"""
    return f"COL{random.randint(100000, 999999)}"

def generate_teacher_id():
    """Generate unique teacher ID"""
    return f"TCH{random.randint(100000, 999999)}"

def generate_promo_code():
    """Generate random promo code"""
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))

# ----------------- COLLEGE/ADMIN -----------------
def create_college(db: Session, college: schemas.CollegeCreate):
    # Generate unique college ID
    college_id = generate_college_id()
    while db.query(models.College).filter(models.College.college_id == college_id).first():
        college_id = generate_college_id()
    
    # Check if email already exists
    existing_college = db.query(models.College).filter(models.College.email == college.email).first()
    if existing_college:
        raise ValueError("Email already registered")
    
    hashed_pw = hash_password(college.password)
    db_college = models.College(
        college_id=college_id,
        name=college.name,
        state=college.state,
        district=college.district,
        email=college.email,
        password=hashed_pw
    )
    db.add(db_college)
    db.commit()
    db.refresh(db_college)
    return db_college

def generate_promocode(db: Session, college_id: int, hours_valid: int = None):
    if hours_valid is None:
        hours_valid = settings.DEFAULT_PROMOCODE_VALIDITY_HOURS
    if hours_valid > settings.MAX_PROMOCODE_VALIDITY_HOURS:
        hours_valid = settings.MAX_PROMOCODE_VALIDITY_HOURS
    
    code = generate_promo_code()
    while db.query(models.PromoCode).filter(models.PromoCode.code == code).first():
        code = generate_promo_code()
    
    expires_at = datetime.utcnow() + timedelta(hours=hours_valid)
    
    promo = models.PromoCode(
        code=code,
        college_id=college_id,
        expires_at=expires_at
    )
    db.add(promo)
    db.commit()
    db.refresh(promo)
    return code, expires_at

# ----------------- TEACHER -----------------
def create_teacher(db: Session, teacher: schemas.TeacherSignup):
    # Validate college
    college = db.query(models.College).filter(models.College.college_id == teacher.college_id).first()
    if not college:
        raise ValueError("Invalid college ID")
    
    # Validate promo code
    promo = db.query(models.PromoCode).filter(
        models.PromoCode.code == teacher.promo_code,
        models.PromoCode.college_id == college.id,
        models.PromoCode.is_active == True,
        models.PromoCode.expires_at > datetime.utcnow()
    ).first()
    if not promo:
        raise ValueError("Invalid or expired promo code")
    
    # Generate teacher ID if not provided
    teacher_id = teacher.teacher_id if teacher.teacher_id else generate_teacher_id()
    while db.query(models.Teacher).filter(models.Teacher.teacher_id == teacher_id).first():
        teacher_id = generate_teacher_id()
    
    # Check if email already exists
    existing_teacher = db.query(models.Teacher).filter(models.Teacher.email == teacher.email).first()
    if existing_teacher:
        raise ValueError("Email already registered")
    
    hashed_pw = hash_password(teacher.password)
    db_teacher = models.Teacher(
        teacher_id=teacher_id,
        name=teacher.name,
        email=teacher.email,
        department=teacher.department,
        password=hashed_pw,
        college_id=college.id
    )
    db.add(db_teacher)
    db.commit()
    db.refresh(db_teacher)
    return db_teacher

def get_pending_students(db: Session, college_id: int, department: str = None):
    query = db.query(models.Student).filter(
        models.Student.college_id == college_id,
        models.Student.approved == False
    )
    if department:
        query = query.filter(models.Student.department == department)
    return query.all()

def set_student_approval(db: Session, college_id: int, register_number: str, approved: bool):
    student = db.query(models.Student).filter(
        models.Student.register_number == register_number,
        models.Student.college_id == college_id
    ).first()
    if not student:
        raise ValueError("Student not found")
    
    student.approved = approved
    db.commit()
    db.refresh(student)
    return student

# ----------------- STUDENT -----------------
def create_student(db: Session, student: schemas.StudentSignup):
    # Validate college
    college = db.query(models.College).filter(models.College.college_id == student.college_id).first()
    if not college:
        raise ValueError("Invalid college ID")
    
    # Check if register number already exists
    existing_student = db.query(models.Student).filter(
        models.Student.register_number == student.register_number
    ).first()
    if existing_student:
        raise ValueError("Register number already exists")
    
    hashed_pw = hash_password(student.password)
    db_student = models.Student(
        name=student.name,
        register_number=student.register_number,
        year=student.year,
        department=student.department,
        password=hashed_pw,
        college_id=college.id,
        approved=False  # Requires teacher approval
    )
    db.add(db_student)
    db.commit()
    db.refresh(db_student)
    return db_student

# ----------------- GENERAL DETAILS -----------------
def create_general_detail(db: Session, college_id: int, detail: schemas.GeneralDetailCreate):
    db_detail = models.GeneralDetail(
        title=detail.title,
        description=detail.description,
        type=detail.type,
        college_id=college_id
    )
    db.add(db_detail)
    db.commit()
    db.refresh(db_detail)
    return db_detail

def list_general_details(db: Session, college_id: int, detail_type: str = None):
    query = db.query(models.GeneralDetail).filter(models.GeneralDetail.college_id == college_id)
    if detail_type:
        query = query.filter(models.GeneralDetail.type == detail_type)
    return query.order_by(models.GeneralDetail.created_at.desc()).all()

def update_general_detail(db: Session, detail_id: int, title: str, description: str):
    detail = db.query(models.GeneralDetail).filter(models.GeneralDetail.id == detail_id).first()
    if not detail:
        raise ValueError("General detail not found")
    
    detail.title = title
    detail.description = description
    detail.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(detail)
    return detail

def delete_general_detail(db: Session, detail_id: int):
    detail = db.query(models.GeneralDetail).filter(models.GeneralDetail.id == detail_id).first()
    if detail:
        db.delete(detail)
        db.commit()
    return True

# ----------------- COLLEGE TIMINGS -----------------
def create_timing(db: Session, timing: schemas.TimingCreate):
    db_timing = models.CollegeTiming(
        day=timing.day,
        start_time=timing.start_time,
        end_time=timing.end_time,
        description=timing.description,
        college_id=timing.college_id
    )
    db.add(db_timing)
    db.commit()
    db.refresh(db_timing)
    return db_timing

def list_timings(db: Session, college_id: int):
    return db.query(models.CollegeTiming).filter(
        models.CollegeTiming.college_id == college_id
    ).order_by(models.CollegeTiming.day).all()

def delete_timing(db: Session, timing_id: int):
    timing = db.query(models.CollegeTiming).filter(models.CollegeTiming.id == timing_id).first()
    if timing:
        db.delete(timing)
        db.commit()
    return True

# ----------------- LOST & FOUND -----------------
def create_lostfound(db: Session, user_type: str, user_id: int, item: schemas.LostFoundCreate):
    db_item = models.LostFound(
        title=item.title,
        description=item.description,
        type=item.type,
        contact_info=item.contact_info,
        college_id=item.college_id,
        posted_by_type=user_type,
        posted_by_id=user_id
    )
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    return db_item

def list_lostfound(db: Session, college_id: int):
    return db.query(models.LostFound).filter(
        models.LostFound.college_id == college_id
    ).order_by(models.LostFound.created_at.desc()).all()

def delete_lostfound(db: Session, item_id: int):
    item = db.query(models.LostFound).filter(models.LostFound.id == item_id).first()
    if item:
        db.delete(item)
        db.commit()
    return True

# ----------------- NOTICES -----------------
def create_notice(db: Session, college_id: int, title: str, body: str, category: str, teacher_id: int = None):
    db_notice = models.Notice(
        title=title,
        description=body,
        category=category,
        teacher_id=teacher_id,
        college_id=college_id
    )
    db.add(db_notice)
    db.commit()
    db.refresh(db_notice)
    return db_notice

def list_notices(db: Session, college_id: int):
    return db.query(models.Notice).filter(
        models.Notice.college_id == college_id
    ).order_by(models.Notice.created_at.desc()).all()

def update_notice(db: Session, notice_id: int, title: str, body: str, category: str):
    notice = db.query(models.Notice).filter(models.Notice.id == notice_id).first()
    if not notice:
        raise ValueError("Notice not found")
    
    notice.title = title
    notice.description = body
    notice.category = category
    notice.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(notice)
    return notice

def delete_notice(db: Session, notice_id: int):
    notice = db.query(models.Notice).filter(models.Notice.id == notice_id).first()
    if notice:
        db.delete(notice)
        db.commit()
    return True

# ----------------- ASSIGNMENTS -----------------
def create_assignment(db: Session, assignment: schemas.AssignmentCreate, teacher_id: int):
    db_assignment = models.Assignment(
        title=assignment.title,
        description=assignment.description,
        due_date=assignment.due_date,
        department=assignment.department,
        teacher_id=teacher_id,
        college_id=assignment.college_id
    )
    db.add(db_assignment)
    db.commit()
    db.refresh(db_assignment)
    return db_assignment

def list_assignments(db: Session, college_id: int, department: str = None):
    query = db.query(models.Assignment).filter(models.Assignment.college_id == college_id)
    if department:
        query = query.filter(models.Assignment.department == department)
    return query.order_by(models.Assignment.created_at.desc()).all()

def update_assignment(db: Session, assignment_id: int, assignment: schemas.AssignmentCreate):
    db_assignment = db.query(models.Assignment).filter(models.Assignment.id == assignment_id).first()
    if not db_assignment:
        raise ValueError("Assignment not found")
    
    db_assignment.title = assignment.title
    db_assignment.description = assignment.description
    db_assignment.due_date = assignment.due_date
    db_assignment.department = assignment.department
    db_assignment.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(db_assignment)
    return db_assignment

def delete_assignment(db: Session, assignment_id: int):
    assignment = db.query(models.Assignment).filter(models.Assignment.id == assignment_id).first()
    if assignment:
        db.delete(assignment)
        db.commit()
    return True

# ----------------- EXAM TIMETABLES -----------------
def create_exam(db: Session, exam: schemas.ExamCreate, teacher_id: int):
    db_exam = models.ExamTimetable(
        subject=exam.subject,
        exam_date=exam.exam_date,
        exam_time=exam.exam_time,
        department=exam.department,
        teacher_id=teacher_id,
        college_id=exam.college_id
    )
    db.add(db_exam)
    db.commit()
    db.refresh(db_exam)
    return db_exam

def list_exams(db: Session, college_id: int, department: str = None):
    query = db.query(models.ExamTimetable).filter(models.ExamTimetable.college_id == college_id)
    if department:
        query = query.filter(models.ExamTimetable.department == department)
    return query.order_by(models.ExamTimetable.exam_date, models.ExamTimetable.exam_time).all()

def update_exam(db: Session, exam_id: int, exam: schemas.ExamCreate):
    db_exam = db.query(models.ExamTimetable).filter(models.ExamTimetable.id == exam_id).first()
    if not db_exam:
        raise ValueError("Exam not found")
    
    db_exam.subject = exam.subject
    db_exam.exam_date = exam.exam_date
    db_exam.exam_time = exam.exam_time
    db_exam.department = exam.department
    db_exam.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(db_exam)
    return db_exam

def delete_exam(db: Session, exam_id: int):
    exam = db.query(models.ExamTimetable).filter(models.ExamTimetable.id == exam_id).first()
    if exam:
        db.delete(exam)
        db.commit()
    return True

# ----------------- HELPER FUNCTIONS -----------------
def get_college_by_id(db: Session, college_id: str):
    """Get college by college_id string"""
    return db.query(models.College).filter(models.College.college_id == college_id).first()

def get_college_by_internal_id(db: Session, college_id: int):
    """Get college by internal integer ID"""
    return db.query(models.College).filter(models.College.id == college_id).first()

def get_teacher_by_id(db: Session, teacher_id: str):
    """Get teacher by teacher_id string"""
    return db.query(models.Teacher).filter(models.Teacher.teacher_id == teacher_id).first()

def get_teacher_by_internal_id(db: Session, teacher_id: int):
    """Get teacher by internal integer ID"""
    return db.query(models.Teacher).filter(models.Teacher.id == teacher_id).first()

def get_student_by_register(db: Session, register_number: str):
    """Get student by register number"""
    return db.query(models.Student).filter(models.Student.register_number == register_number).first()

def get_student_by_internal_id(db: Session, student_id: int):
    """Get student by internal integer ID"""
    return db.query(models.Student).filter(models.Student.id == student_id).first()

# ----------------- STATISTICS AND REPORTING -----------------
def get_college_stats(db: Session, college_id: int):
    """Get statistics for a college"""
    total_teachers = db.query(models.Teacher).filter(models.Teacher.college_id == college_id).count()
    total_students = db.query(models.Student).filter(models.Student.college_id == college_id).count()
    approved_students = db.query(models.Student).filter(
        models.Student.college_id == college_id,
        models.Student.approved == True
    ).count()
    pending_students = total_students - approved_students
    
    total_notices = db.query(models.Notice).filter(models.Notice.college_id == college_id).count()
    total_assignments = db.query(models.Assignment).filter(models.Assignment.college_id == college_id).count()
    total_exams = db.query(models.ExamTimetable).filter(models.ExamTimetable.college_id == college_id).count()
    
    return {
        "total_teachers": total_teachers,
        "total_students": total_students,
        "approved_students": approved_students,
        "pending_students": pending_students,
        "total_notices": total_notices,
        "total_assignments": total_assignments,
        "total_exams": total_exams
    }
