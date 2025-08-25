from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session
from typing import List, Optional
from database import Base, engine, get_db
import models, schemas, crud, auth
from config import settings

# Create DB tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="College Buddy API", version="1.0.0")

# CORS for development
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Root endpoint with enhanced web interface
@app.get("/", response_class=HTMLResponse)
async def root():
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>College Buddy API</title>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <style>
            body { 
                font-family: Arial, sans-serif; 
                margin: 0; 
                padding: 20px; 
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
            }
            .container { 
                max-width: 1200px; 
                margin: 0 auto;
                background: rgba(255, 255, 255, 0.1);
                padding: 30px;
                border-radius: 15px;
                backdrop-filter: blur(10px);
            }
            .header {
                text-align: center;
                margin-bottom: 40px;
            }
            .header h1 {
                font-size: 3em;
                margin: 0;
                text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
            }
            .roles {
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(350px, 1fr));
                gap: 30px;
                margin: 40px 0;
            }
            .role-card {
                background: rgba(255, 255, 255, 0.15);
                padding: 25px;
                border-radius: 10px;
                border: 1px solid rgba(255, 255, 255, 0.2);
            }
            .role-card h2 {
                color: #FFD700;
                margin-top: 0;
                font-size: 1.8em;
            }
            .endpoint { 
                background: rgba(255, 255, 255, 0.1); 
                padding: 12px; 
                margin: 8px 0; 
                border-radius: 5px;
                border-left: 4px solid #FFD700;
            }
            .method { 
                font-weight: bold; 
                color: #00FF7F; 
                font-family: monospace;
            }
            .description {
                font-size: 0.9em;
                opacity: 0.9;
                margin: 10px 0;
            }
            .features {
                margin: 20px 0;
            }
            .features h3 {
                color: #87CEEB;
                margin: 15px 0 10px 0;
            }
            .features ul {
                margin: 0;
                padding-left: 20px;
            }
            .features li {
                margin: 5px 0;
            }
            .api-links {
                text-align: center;
                margin-top: 40px;
                padding: 20px;
                background: rgba(255, 255, 255, 0.1);
                border-radius: 10px;
            }
            .api-links a {
                color: #FFD700;
                text-decoration: none;
                margin: 0 20px;
                font-weight: bold;
                font-size: 1.1em;
            }
            .api-links a:hover {
                text-shadow: 0 0 10px #FFD700;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>🎓 College Buddy API</h1>
                <p class="description">A comprehensive college management system for Admins, Teachers, and Students</p>
            </div>
            
            <div class="roles">
                <div class="role-card">
                    <h2>👨‍💼 Admin Panel</h2>
                    <div class="features">
                        <h3>Authentication:</h3>
                        <div class="endpoint"><span class="method">POST</span> /admin/colleges/ - Register College</div>
                        <div class="endpoint"><span class="method">POST</span> /admin/login/ - Admin Login</div>
                        
                        <h3>Promo Code Management:</h3>
                        <div class="endpoint"><span class="method">POST</span> /admin/colleges/{college_id}/promocode/ - Generate Promo Code</div>
                        
                        <h3>College Management:</h3>
                        <div class="endpoint"><span class="method">POST</span> /admin/general-details/ - Add General Details</div>
                        <div class="endpoint"><span class="method">GET</span> /admin/general-details/ - List General Details</div>
                        <div class="endpoint"><span class="method">PUT</span> /admin/general-details/{detail_id} - Update Details</div>
                        <div class="endpoint"><span class="method">DELETE</span> /admin/general-details/{detail_id} - Delete Details</div>
                        <div class="endpoint"><span class="method">POST</span> /admin/college-timings/ - Add College Timings</div>
                        <div class="endpoint"><span class="method">POST</span> /admin/notices/ - Create College Notice</div>
                    </div>
                </div>

                <div class="role-card">
                    <h2>👩‍🏫 Teacher Portal</h2>
                    <div class="features">
                        <h3>Authentication:</h3>
                        <div class="endpoint"><span class="method">POST</span> /teachers/signup/ - Teacher Signup</div>
                        <div class="endpoint"><span class="method">POST</span> /teachers/login/ - Teacher Login</div>
                        
                        <h3>Student Management:</h3>
                        <div class="endpoint"><span class="method">GET</span> /teachers/pending-students/ - View Pending Students</div>
                        <div class="endpoint"><span class="method">PUT</span> /teachers/students/approve/ - Approve/Reject Students</div>
                        
                        <h3>Content Creation:</h3>
                        <div class="endpoint"><span class="method">POST</span> /teachers/notices/ - Create Notice</div>
                        <div class="endpoint"><span class="method">POST</span> /assignments/ - Create Assignment</div>
                        <div class="endpoint"><span class="method">PUT</span> /assignments/{assignment_id} - Update Assignment</div>
                        <div class="endpoint"><span class="method">DELETE</span> /assignments/{assignment_id} - Delete Assignment</div>
                        <div class="endpoint"><span class="method">POST</span> /exams/ - Create Exam</div>
                        <div class="endpoint"><span class="method">PUT</span> /exams/{exam_id} - Update Exam</div>
                        <div class="endpoint"><span class="method">DELETE</span> /exams/{exam_id} - Delete Exam</div>
                    </div>
                </div>

                <div class="role-card">
                    <h2>👨‍🎓 Student Portal</h2>
                    <div class="features">
                        <h3>Authentication:</h3>
                        <div class="endpoint"><span class="method">POST</span> /students/signup/ - Student Signup</div>
                        <div class="endpoint"><span class="method">POST</span> /students/login/ - Student Login</div>
                        
                        <h3>Content Access:</h3>
                        <div class="endpoint"><span class="method">GET</span> /colleges/{college_id}/notices/ - View Notices</div>
                        <div class="endpoint"><span class="method">GET</span> /colleges/{college_id}/assignments/ - View Assignments</div>
                        <div class="endpoint"><span class="method">GET</span> /colleges/{college_id}/exams/ - View Exams</div>
                        <div class="endpoint"><span class="method">GET</span> /colleges/{college_id}/general-details/ - View General Details</div>
                        <div class="endpoint"><span class="method">GET</span> /colleges/{college_id}/timings/ - View College Timings</div>
                    </div>
                </div>
            </div>

            <div class="role-card">
                <h2>🔄 Common Features</h2>
                <div class="features">
                    <h3>Lost & Found:</h3>
                    <div class="endpoint"><span class="method">POST</span> /lost-found/ - Post Lost/Found Item</div>
                    <div class="endpoint"><span class="method">GET</span> /colleges/{college_id}/lost-found/ - View Lost & Found</div>
                    <div class="endpoint"><span class="method">DELETE</span> /lost-found/{item_id} - Delete Item</div>
                    
                    <h3>Public Views:</h3>
                    <div class="endpoint"><span class="method">GET</span> /colleges/{college_id}/notices/ - Public Notice View</div>
                    <div class="endpoint"><span class="method">GET</span> /colleges/{college_id}/assignments/ - Public Assignment View</div>
                    <div class="endpoint"><span class="method">GET</span> /colleges/{college_id}/exams/ - Public Exam View</div>
                </div>
            </div>

            <div class="api-links">
                <p><strong>📚 API Documentation:</strong></p>
                <a href="/docs" target="_blank">Swagger UI Documentation</a>
                <a href="/redoc" target="_blank">ReDoc Documentation</a>
            </div>
        </div>
    </body>
    </html>
    """

# ------------- ADMIN / COLLEGE ENDPOINTS -------------

@app.post("/admin/colleges/", response_model=schemas.CollegeOut, tags=["Admin"])
def create_college(payload: schemas.CollegeCreate, db: Session = Depends(get_db)):
    """Register a new college - Admin signup"""
    try:
        college = crud.create_college(db, payload)
        return college
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"College creation failed: {str(e)}")

@app.post("/admin/login/", tags=["Admin"])
def admin_login(payload: schemas.CollegeLogin, db: Session = Depends(get_db)):
    """Admin login endpoint"""
    college = auth.authenticate_admin(db, payload.college_id, payload.password)
    token = auth.create_access_token({
        "sub": str(college.id), 
        "user_type": "admin",
        "college_id": college.id
    })
    return {
        "access_token": token, 
        "token_type": "bearer", 
        "college_id": college.college_id, 
        "college_name": college.name,
        "user_type": "admin"
    }

@app.post("/admin/colleges/{college_id}/promocode/", response_model=schemas.PromoOut, tags=["Admin"])
def generate_promo(
    college_id: int, 
    body: schemas.PromoCreate, 
    current_admin: models.College = Depends(auth.get_current_admin), 
    db: Session = Depends(get_db)
):
    """Generate promotional code for teacher registration"""
    if current_admin.id != college_id:
        raise HTTPException(status_code=403, detail="Access denied: Not your college")
    
    code, expires_at = crud.generate_promocode(db, college_id, body.hours_valid)
    return {
        "id": 0,  # Placeholder
        "code": code, 
        "expires_at": expires_at.isoformat(),
        "is_active": True,
        "college_id": college_id
    }

@app.post("/admin/general-details/", response_model=schemas.GeneralDetailOut, tags=["Admin"])
def create_general_detail(
    payload: schemas.GeneralDetailCreate,
    current_admin: models.College = Depends(auth.get_current_admin),
    db: Session = Depends(get_db)
):
    """Add general details (events, general notices)"""
    detail = crud.create_general_detail(db, current_admin.id, payload)
    return detail

@app.get("/admin/general-details/", response_model=List[schemas.GeneralDetailOut], tags=["Admin"])
def list_admin_general_details(
    detail_type: Optional[str] = None,
    current_admin: models.College = Depends(auth.get_current_admin),
    db: Session = Depends(get_db)
):
    """List general details for admin"""
    return crud.list_general_details(db, current_admin.id, detail_type)

@app.put("/admin/general-details/{detail_id}", response_model=schemas.GeneralDetailOut, tags=["Admin"])
def update_general_detail(
    detail_id: int,
    payload: schemas.GeneralDetailUpdate,
    current_admin: models.College = Depends(auth.get_current_admin),
    db: Session = Depends(get_db)
):
    """Update general detail"""
    try:
        return crud.update_general_detail(db, detail_id, payload.title, payload.description)
    except ValueError as ve:
        raise HTTPException(status_code=404, detail=str(ve))

@app.delete("/admin/general-details/{detail_id}", tags=["Admin"])
def delete_general_detail(
    detail_id: int,
    current_admin: models.College = Depends(auth.get_current_admin),
    db: Session = Depends(get_db)
):
    """Delete general detail"""
    crud.delete_general_detail(db, detail_id)
    return {"message": "General detail deleted successfully"}

@app.post("/admin/college-timings/", response_model=schemas.TimingOut, tags=["Admin"])
def create_timing(
    payload: schemas.TimingCreate, 
    current_admin: models.College = Depends(auth.get_current_admin),
    db: Session = Depends(get_db)
):
    """Add college timings"""
    # Auto-set college_id from current admin
    payload.college_id = current_admin.id
    return crud.create_timing(db, payload)

@app.get("/admin/college-timings/", response_model=List[schemas.TimingOut], tags=["Admin"])
def list_admin_timings(
    current_admin: models.College = Depends(auth.get_current_admin),
    db: Session = Depends(get_db)
):
    """List college timings for admin"""
    return crud.list_timings(db, current_admin.id)

@app.delete("/admin/college-timings/{timing_id}", tags=["Admin"])
def delete_timing(
    timing_id: int,
    current_admin: models.College = Depends(auth.get_current_admin),
    db: Session = Depends(get_db)
):
    """Delete college timing"""
    crud.delete_timing(db, timing_id)
    return {"message": "College timing deleted successfully"}

@app.post("/admin/notices/", response_model=schemas.NoticeOut, tags=["Admin"])
def admin_create_notice(
    payload: schemas.NoticeCreate,
    current_admin: models.College = Depends(auth.get_current_admin),
    db: Session = Depends(get_db)
):
    """Create college-wide notice (Admin only)"""
    # Auto-set college_id from current admin
    payload.college_id = current_admin.id
    notice = crud.create_notice(db, payload.college_id, payload.title, payload.body, payload.category, None)
    return notice

# ------------- TEACHER ENDPOINTS -------------

@app.post("/teachers/signup/", response_model=schemas.TeacherOut, tags=["Teacher"])
def teacher_signup(payload: schemas.TeacherSignup, db: Session = Depends(get_db)):
    """Teacher registration with promo code"""
    try:
        teacher = crud.create_teacher(db, payload)
        return teacher
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Teacher signup failed: {str(e)}")

@app.post("/teachers/login/", tags=["Teacher"])
def teacher_login(payload: schemas.TeacherLogin, db: Session = Depends(get_db)):
    """Teacher login endpoint"""
    teacher = auth.authenticate_teacher(db, payload.teacher_id, payload.password)
    token = auth.create_access_token({
        "sub": str(teacher.id), 
        "user_type": "teacher", 
        "college_id": teacher.college_id,
        "department": teacher.department
    })
    return {
        "access_token": token, 
        "token_type": "bearer", 
        "teacher_id": teacher.teacher_id, 
        "college_id": teacher.college_id,
        "department": teacher.department,
        "user_type": "teacher"
    }

@app.get("/teachers/pending-students/", response_model=List[schemas.StudentOut], tags=["Teacher"])
def list_pending_students(
    department: Optional[str] = None,
    current_teacher: models.Teacher = Depends(auth.get_current_teacher),
    db: Session = Depends(get_db)
):
    """Get list of students pending approval"""
    students = crud.get_pending_students(db, current_teacher.college_id, department or current_teacher.department)
    return students

@app.put("/teachers/students/approve/", response_model=schemas.StudentOut, tags=["Teacher"])
def approve_student(
    payload: schemas.StudentApprove,
    current_teacher: models.Teacher = Depends(auth.get_current_teacher),
    db: Session = Depends(get_db)
):
    """Approve or reject student"""
    try:
        student = crud.set_student_approval(db, current_teacher.college_id, payload.register_number, payload.approved)
        return student
    except ValueError as ve:
        raise HTTPException(status_code=404, detail=str(ve))

@app.post("/teachers/notices/", response_model=schemas.NoticeOut, tags=["Teacher"])
def teacher_create_notice(
    payload: schemas.NoticeCreate,
    current_teacher: models.Teacher = Depends(auth.get_current_teacher),
    db: Session = Depends(get_db)
):
    """Create notice (Teacher)"""
    # Auto-set college_id from current teacher
    payload.college_id = current_teacher.college_id
    notice = crud.create_notice(db, payload.college_id, payload.title, payload.body, payload.category, current_teacher.id)
    return notice

# ------------- STUDENT ENDPOINTS -------------

@app.post("/students/signup/", response_model=schemas.StudentOut, tags=["Student"])
def student_signup(payload: schemas.StudentSignup, db: Session = Depends(get_db)):
    """Student registration"""
    try:
        student = crud.create_student(db, payload)
        return student
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Student signup failed: {str(e)}")

@app.post("/students/login/", tags=["Student"])
def student_login(payload: schemas.StudentLogin, db: Session = Depends(get_db)):
    """Student login endpoint"""
    student = auth.authenticate_student(db, payload.college_id, payload.register_number, payload.password)
    token = auth.create_access_token({
        "sub": str(student.id), 
        "user_type": "student", 
        "college_id": student.college_id,
        "department": student.department
    })
    return {
        "access_token": token, 
        "token_type": "bearer", 
        "register_number": student.register_number, 
        "college_id": student.college_id,
        "department": student.department,
        "user_type": "student"
    }

# ------------- ASSIGNMENT ENDPOINTS -------------

@app.post("/assignments/", response_model=schemas.AssignmentOut, tags=["Assignments"])
def create_assignment(
    payload: schemas.AssignmentCreate,
    current_teacher: models.Teacher = Depends(auth.get_current_teacher),
    db: Session = Depends(get_db)
):
    """Create assignment (Teacher only)"""
    # Auto-set college_id from current teacher
    payload.college_id = current_teacher.college_id
    assignment = crud.create_assignment(db, payload, current_teacher.id)
    return assignment

@app.put("/assignments/{assignment_id}", response_model=schemas.AssignmentOut, tags=["Assignments"])
def update_assignment(
    assignment_id: int,
    payload: schemas.AssignmentCreate,
    current_teacher: models.Teacher = Depends(auth.get_current_teacher),
    db: Session = Depends(get_db)
):
    """Update assignment (Teacher only)"""
    try:
        assignment = crud.update_assignment(db, assignment_id, payload)
        return assignment
    except ValueError as ve:
        raise HTTPException(status_code=404, detail=str(ve))

@app.delete("/assignments/{assignment_id}", tags=["Assignments"])
def delete_assignment(
    assignment_id: int,
    current_teacher: models.Teacher = Depends(auth.get_current_teacher),
    db: Session = Depends(get_db)
):
    """Delete assignment (Teacher only)"""
    crud.delete_assignment(db, assignment_id)
    return {"message": "Assignment deleted successfully"}

# ------------- EXAM ENDPOINTS -------------

@app.post("/exams/", response_model=schemas.ExamOut, tags=["Exams"])
def create_exam(
    payload: schemas.ExamCreate,
    current_teacher: models.Teacher = Depends(auth.get_current_teacher),
    db: Session = Depends(get_db)
):
    """Create exam (Teacher only)"""
    # Auto-set college_id from current teacher
    payload.college_id = current_teacher.college_id
    exam = crud.create_exam(db, payload, current_teacher.id)
    return exam

@app.put("/exams/{exam_id}", response_model=schemas.ExamOut, tags=["Exams"])
def update_exam(
    exam_id: int,
    payload: schemas.ExamCreate,
    current_teacher: models.Teacher = Depends(auth.get_current_teacher),
    db: Session = Depends(get_db)
):
    """Update exam (Teacher only)"""
    try:
        exam = crud.update_exam(db, exam_id, payload)
        return exam
    except ValueError as ve:
        raise HTTPException(status_code=404, detail=str(ve))

@app.delete("/exams/{exam_id}", tags=["Exams"])
def delete_exam(
    exam_id: int,
    current_teacher: models.Teacher = Depends(auth.get_current_teacher),
    db: Session = Depends(get_db)
):
    """Delete exam (Teacher only)"""
    crud.delete_exam(db, exam_id)
    return {"message": "Exam deleted successfully"}

# ------------- LOST & FOUND ENDPOINTS -------------

@app.post("/lost-found/", response_model=schemas.LostFoundOut, tags=["Lost & Found"])
def create_lostfound(
    payload: schemas.LostFoundCreate,
    token_data: dict = Depends(auth.verify_token),
    db: Session = Depends(get_db)
):
    """Create lost & found item"""
    user_type = token_data.get("user_type")
    user_id = int(token_data.get("sub"))
    item = crud.create_lostfound(db, user_type, user_id, payload)
    return item

@app.delete("/lost-found/{item_id}", tags=["Lost & Found"])
def delete_lostfound(
    item_id: int,
    token_data: dict = Depends(auth.verify_token),
    db: Session = Depends(get_db)
):
    """Delete lost & found item"""
    crud.delete_lostfound(db, item_id)
    return {"message": "Lost & Found item deleted successfully"}

# ------------- COMMON VIEW ENDPOINTS -------------

@app.get("/colleges/{college_id}/notices/", response_model=List[schemas.NoticeOut], tags=["Public Views"])
def get_notices(college_id: str, db: Session = Depends(get_db)):
    """Get all notices for a college (public view)"""
    college = crud.get_college_by_id(db, college_id)
    if not college:
        raise HTTPException(status_code=404, detail="College not found")
    return crud.list_notices(db, college.id)

@app.get("/colleges/{college_id}/assignments/", response_model=List[schemas.AssignmentOut], tags=["Public Views"])
def get_assignments(college_id: str, department: Optional[str] = None, db: Session = Depends(get_db)):
    """Get all assignments for a college (public view)"""
    college = crud.get_college_by_id(db, college_id)
    if not college:
        raise HTTPException(status_code=404, detail="College not found")
    return crud.list_assignments(db, college.id, department)

@app.get("/colleges/{college_id}/exams/", response_model=List[schemas.ExamOut], tags=["Public Views"])
def get_exams(college_id: str, department: Optional[str] = None, db: Session = Depends(get_db)):
    """Get all exams for a college (public view)"""
    college = crud.get_college_by_id(db, college_id)
    if not college:
        raise HTTPException(status_code=404, detail="College not found")
    return crud.list_exams(db, college.id, department)

@app.get("/colleges/{college_id}/general-details/", response_model=List[schemas.GeneralDetailOut], tags=["Public Views"])
def get_general_details(college_id: str, detail_type: Optional[str] = None, db: Session = Depends(get_db)):
    """Get general details for a college (public view)"""
    college = crud.get_college_by_id(db, college_id)
    if not college:
        raise HTTPException(status_code=404, detail="College not found")
    return crud.list_general_details(db, college.id, detail_type)

@app.get("/colleges/{college_id}/timings/", response_model=List[schemas.TimingOut], tags=["Public Views"])
def get_timings(college_id: str, db: Session = Depends(get_db)):
    """Get college timings (public view)"""
    college = crud.get_college_by_id(db, college_id)
    if not college:
        raise HTTPException(status_code=404, detail="College not found")
    return crud.list_timings(db, college.id)

@app.get("/colleges/{college_id}/lost-found/", response_model=List[schemas.LostFoundOut], tags=["Public Views"])
def get_lostfound(college_id: str, db: Session = Depends(get_db)):
    """Get lost & found items for a college (public view)"""
    college = crud.get_college_by_id(db, college_id)
    if not college:
        raise HTTPException(status_code=404, detail="College not found")
    return crud.list_lostfound(db, college.id)

# ------------- HEALTH CHECK -------------

@app.get("/health", tags=["Health"])
def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "message": "College Buddy API is running"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

 
