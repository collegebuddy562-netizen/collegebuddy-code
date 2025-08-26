import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import requests
import json
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
import threading

class CollegeBuddyGUI:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("College Buddy - Management System")
        self.root.geometry("1200x800")
        self.root.configure(bg='#f0f0f0')
        
        # API Configuration
        self.api_base = "http://127.0.0.1:8000"
        self.current_user = None
        self.access_token = None
        self.user_type = None
        
        # Style configuration
        self.setup_styles()
        
        # Initialize main application
        self.setup_main_window()
        
    def setup_styles(self):
        """Configure ttk styles"""
        style = ttk.Style()
        style.theme_use('clam')
        
        # Configure custom styles
        style.configure('Title.TLabel', font=('Arial', 16, 'bold'), background='#f0f0f0')
        style.configure('Heading.TLabel', font=('Arial', 12, 'bold'), background='#f0f0f0')
        style.configure('Custom.TButton', font=('Arial', 10, 'bold'))
        
    def setup_main_window(self):
        """Setup the main application window"""
        self.clear_window()
        
        # Title
        title_frame = tk.Frame(self.root, bg='#2c3e50', height=80)
        title_frame.pack(fill=tk.X, pady=(0, 20))
        title_frame.pack_propagate(False)
        
        title_label = tk.Label(
            title_frame, 
            text="College Buddy Management System", 
            font=('Arial', 20, 'bold'),
            bg='#2c3e50', 
            fg='white'
        )
        title_label.pack(expand=True)
        
        # Main content frame
        content_frame = tk.Frame(self.root, bg='#f0f0f0')
        content_frame.pack(expand=True, fill=tk.BOTH, padx=50, pady=20)
        
        # Welcome message
        welcome_label = ttk.Label(
            content_frame,
            text="Welcome to College Buddy\nSelect your role to continue:",
            style='Title.TLabel',
            justify=tk.CENTER
        )
        welcome_label.pack(pady=(0, 40))
        
        # Role selection buttons
        button_frame = tk.Frame(content_frame, bg='#f0f0f0')
        button_frame.pack()
        
        # Admin button
        admin_btn = tk.Button(
            button_frame,
            text="👨‍💼 ADMIN",
            font=('Arial', 14, 'bold'),
            bg='#3498db',
            fg='white',
            padx=30,
            pady=20,
            command=self.show_admin_login,
            cursor='hand2'
        )
        admin_btn.pack(side=tk.LEFT, padx=20)
        
        # Teacher button
        teacher_btn = tk.Button(
            button_frame,
            text="👩‍🏫 TEACHER",
            font=('Arial', 14, 'bold'),
            bg='#27ae60',
            fg='white',
            padx=30,
            pady=20,
            command=self.show_teacher_options,
            cursor='hand2'
        )
        teacher_btn.pack(side=tk.LEFT, padx=20)
        
        # Student button
        student_btn = tk.Button(
            button_frame,
            text="👨‍🎓 STUDENT",
            font=('Arial', 14, 'bold'),
            bg='#e74c3c',
            fg='white',
            padx=30,
            pady=20,
            command=self.show_student_options,
            cursor='hand2'
        )
        student_btn.pack(side=tk.LEFT, padx=20)
        
    def clear_window(self):
        """Clear all widgets from the window"""
        for widget in self.root.winfo_children():
            widget.destroy()
            
    def create_header(self, title: str, back_command=None):
        """Create a standard header for pages"""
        header_frame = tk.Frame(self.root, bg='#34495e', height=60)
        header_frame.pack(fill=tk.X)
        header_frame.pack_propagate(False)
        
        if back_command:
            back_btn = tk.Button(
                header_frame,
                text="← Back",
                font=('Arial', 10),
                bg='#2c3e50',
                fg='white',
                command=back_command,
                cursor='hand2'
            )
            back_btn.pack(side=tk.LEFT, padx=10, pady=15)
        
        title_label = tk.Label(
            header_frame,
            text=title,
            font=('Arial', 16, 'bold'),
            bg='#34495e',
            fg='white'
        )
        title_label.pack(side=tk.LEFT, padx=20, pady=15)
        
        if self.current_user:
            logout_btn = tk.Button(
                header_frame,
                text="Logout",
                font=('Arial', 10),
                bg='#e74c3c',
                fg='white',
                command=self.logout,
                cursor='hand2'
            )
            logout_btn.pack(side=tk.RIGHT, padx=10, pady=15)

    def make_request(self, method: str, endpoint: str, data: Dict = None, headers: Dict = None) -> Dict:
        """Make HTTP request to API"""
        url = f"{self.api_base}{endpoint}"
        
        if headers is None:
            headers = {}
            
        if self.access_token:
            headers['Authorization'] = f"Bearer {self.access_token}"
            
        try:
            if method.upper() == 'GET':
                response = requests.get(url, headers=headers)
            elif method.upper() == 'POST':
                headers['Content-Type'] = 'application/json'
                response = requests.post(url, json=data, headers=headers)
            elif method.upper() == 'PUT':
                headers['Content-Type'] = 'application/json'
                response = requests.put(url, json=data, headers=headers)
            elif method.upper() == 'DELETE':
                response = requests.delete(url, headers=headers)
                
            if response.status_code in [200, 201]:
                return {"success": True, "data": response.json()}
            else:
                error_msg = response.json().get('detail', f'HTTP {response.status_code}')
                return {"success": False, "error": error_msg}
                
        except requests.exceptions.ConnectionError:
            return {"success": False, "error": "Cannot connect to server. Please ensure the API is running on http://127.0.0.1:8000"}
        except Exception as e:
            return {"success": False, "error": str(e)}

    # ===== ADMIN FUNCTIONS =====
    
    def show_admin_login(self):
        """Show admin login/signup options"""
        self.clear_window()
        self.create_header("Admin Portal", self.setup_main_window)
        
        content_frame = tk.Frame(self.root, bg='#f0f0f0')
        content_frame.pack(expand=True, fill=tk.BOTH, padx=50, pady=50)
        
        # Login/Signup options
        options_frame = tk.Frame(content_frame, bg='#f0f0f0')
        options_frame.pack()
        
        login_btn = tk.Button(
            options_frame,
            text="Login to Existing College",
            font=('Arial', 12, 'bold'),
            bg='#3498db',
            fg='white',
            padx=20,
            pady=15,
            command=self.show_admin_login_form,
            cursor='hand2'
        )
        login_btn.pack(side=tk.LEFT, padx=20)
        
        signup_btn = tk.Button(
            options_frame,
            text="Register New College",
            font=('Arial', 12, 'bold'),
            bg='#27ae60',
            fg='white',
            padx=20,
            pady=15,
            command=self.show_admin_signup_form,
            cursor='hand2'
        )
        signup_btn.pack(side=tk.LEFT, padx=20)

    def show_admin_login_form(self):
        """Show admin login form"""
        self.clear_window()
        self.create_header("Admin Login", self.show_admin_login)
        
        # Create main frame
        main_frame = tk.Frame(self.root, bg='#f0f0f0')
        main_frame.pack(expand=True, fill=tk.BOTH)
        
        # Center the form
        form_frame = tk.Frame(main_frame, bg='white', relief=tk.RAISED, bd=2)
        form_frame.place(relx=0.5, rely=0.5, anchor=tk.CENTER, width=400, height=300)
        
        tk.Label(form_frame, text="Admin Login", font=('Arial', 16, 'bold'), bg='white').pack(pady=20)
        
        # College ID
        tk.Label(form_frame, text="College ID:", font=('Arial', 10), bg='white').pack(anchor=tk.W, padx=40)
        college_id_entry = tk.Entry(form_frame, font=('Arial', 10), width=30)
        college_id_entry.pack(pady=(5, 15), padx=40)
        
        # Password
        tk.Label(form_frame, text="Password:", font=('Arial', 10), bg='white').pack(anchor=tk.W, padx=40)
        password_entry = tk.Entry(form_frame, font=('Arial', 10), width=30, show='*')
        password_entry.pack(pady=(5, 20), padx=40)
        
        # Login button
        login_btn = tk.Button(
            form_frame,
            text="Login",
            font=('Arial', 12, 'bold'),
            bg='#3498db',
            fg='white',
            command=lambda: self.admin_login(college_id_entry.get(), password_entry.get()),
            cursor='hand2'
        )
        login_btn.pack(pady=10)
        
    def show_admin_signup_form(self):
        """Show admin signup form"""
        self.clear_window()
        self.create_header("Register New College", self.show_admin_login)
        
        # Create scrollable frame
        canvas = tk.Canvas(self.root, bg='#f0f0f0')
        scrollbar = ttk.Scrollbar(self.root, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg='#f0f0f0')
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Form frame
        form_frame = tk.Frame(scrollable_frame, bg='white', relief=tk.RAISED, bd=2)
        form_frame.pack(pady=50, padx=100, fill=tk.X)
        
        tk.Label(form_frame, text="College Registration", font=('Arial', 16, 'bold'), bg='white').pack(pady=20)
        
        # Form fields
        fields = {}
        field_names = [
            ("College Name", "name"),
            ("State", "state"),
            ("District", "district"),
            ("Email", "email"),
            ("Password", "password")
        ]
        
        for label, field in field_names:
            tk.Label(form_frame, text=f"{label}:", font=('Arial', 10), bg='white').pack(anchor=tk.W, padx=40, pady=(10, 2))
            entry = tk.Entry(form_frame, font=('Arial', 10), width=40)
            if field == "password":
                entry.config(show='*')
            entry.pack(pady=(2, 5), padx=40)
            fields[field] = entry
        
        # Register button
        register_btn = tk.Button(
            form_frame,
            text="Register College",
            font=('Arial', 12, 'bold'),
            bg='#27ae60',
            fg='white',
            command=lambda: self.admin_register(fields),
            cursor='hand2'
        )
        register_btn.pack(pady=20)

    def admin_login(self, college_id: str, password: str):
        """Handle admin login"""
        if not college_id or not password:
            messagebox.showerror("Error", "Please fill all fields")
            return
            
        data = {
            "college_id": college_id,
            "password": password
        }
        
        result = self.make_request('POST', '/admin/login/', data)
        
        if result['success']:
            login_data = result['data']
            self.access_token = login_data['access_token']
            self.user_type = "admin"
            self.current_user = {
                'college_id': login_data['college_id'],
                'college_name': login_data['college_name'],
                'type': 'admin'
            }
            messagebox.showinfo("Success", f"Welcome, {login_data['college_name']} Admin!")
            self.show_admin_dashboard()
        else:
            messagebox.showerror("Login Failed", result['error'])

    def admin_register(self, fields: Dict):
        """Handle admin registration"""
        data = {}
        for field, entry in fields.items():
            value = entry.get().strip()
            if not value:
                messagebox.showerror("Error", f"Please fill the {field} field")
                return
            data[field] = value
        
        result = self.make_request('POST', '/admin/colleges/', data)
        
        if result['success']:
            college_data = result['data']
            messagebox.showinfo("Success", f"College registered successfully!\nCollege ID: {college_data['college_id']}")
            self.show_admin_login_form()
        else:
            messagebox.showerror("Registration Failed", result['error'])

    def show_admin_dashboard(self):
        """Show admin dashboard"""
        self.clear_window()
        self.create_header(f"Admin Dashboard - {self.current_user['college_name']}")
        
        # Create notebook for tabs
        notebook = ttk.Notebook(self.root)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # General Details Tab
        general_frame = tk.Frame(notebook, bg='#f0f0f0')
        notebook.add(general_frame, text="General Details")
        self.create_general_details_tab(general_frame)
        
        # College Timings Tab
        timings_frame = tk.Frame(notebook, bg='#f0f0f0')
        notebook.add(timings_frame, text="College Timings")
        self.create_timings_tab(timings_frame)
        
        # Promo Codes Tab
        promo_frame = tk.Frame(notebook, bg='#f0f0f0')
        notebook.add(promo_frame, text="Promo Codes")
        self.create_promo_tab(promo_frame)
        
        # Notices Tab
        notices_frame = tk.Frame(notebook, bg='#f0f0f0')
        notebook.add(notices_frame, text="College Notices")
        self.create_admin_notices_tab(notices_frame)

    def create_general_details_tab(self, parent):
        """Create general details management tab"""
        # Add new detail section
        add_frame = tk.LabelFrame(parent, text="Add General Detail", font=('Arial', 10, 'bold'), bg='#f0f0f0')
        add_frame.pack(fill=tk.X, padx=10, pady=10)
        
        # Type selection
        tk.Label(add_frame, text="Type:", bg='#f0f0f0').pack(anchor=tk.W, padx=10)
        type_var = tk.StringVar(value="event")
        type_combo = ttk.Combobox(add_frame, textvariable=type_var, values=["event", "general", "lostfound"])
        type_combo.pack(anchor=tk.W, padx=10, pady=2)
        
        # Title
        tk.Label(add_frame, text="Title:", bg='#f0f0f0').pack(anchor=tk.W, padx=10, pady=(10, 2))
        title_entry = tk.Entry(add_frame, width=50)
        title_entry.pack(anchor=tk.W, padx=10, pady=2)
        
        # Category
        tk.Label(add_frame, text="Category:", bg='#f0f0f0').pack(anchor=tk.W, padx=10, pady=(10, 2))
        category_var = tk.StringVar(value="general")
        category_combo = ttk.Combobox(add_frame, textvariable=category_var, values=["general", "urgent", "department"])
        category_combo.pack(anchor=tk.W, padx=10, pady=2)
        
        # Body
        tk.Label(add_frame, text="Message:", bg='#f0f0f0').pack(anchor=tk.W, padx=10, pady=(10, 2))
        body_text = scrolledtext.ScrolledText(add_frame, height=4, width=60)
        body_text.pack(anchor=tk.W, padx=10, pady=2)
        
        # Add button
        add_notice_btn = tk.Button(
            add_frame,
            text="Create Notice",
            bg='#9b59b6',
            fg='white',
            command=lambda: self.create_admin_notice(title_entry.get(), body_text.get("1.0", tk.END), category_var.get())
        )
        add_notice_btn.pack(anchor=tk.W, padx=10, pady=10)

    def create_admin_notice(self, title: str, body: str, category: str):
        """Create admin notice"""
        if not title.strip() or not body.strip():
            messagebox.showerror("Error", "Please fill all fields")
            return
            
        data = {
            "title": title.strip(),
            "body": body.strip(),
            "category": category
        }
        
        result = self.make_request('POST', '/admin/notices/', data)
        
        if result['success']:
            messagebox.showinfo("Success", "Notice created successfully!")
        else:
            messagebox.showerror("Error", result['error'])

    # ===== TEACHER FUNCTIONS =====
    
    def show_teacher_options(self):
        """Show teacher login/signup options"""
        self.clear_window()
        self.create_header("Teacher Portal", self.setup_main_window)
        
        content_frame = tk.Frame(self.root, bg='#f0f0f0')
        content_frame.pack(expand=True, fill=tk.BOTH, padx=50, pady=50)
        
        # Login/Signup options
        options_frame = tk.Frame(content_frame, bg='#f0f0f0')
        options_frame.pack()
        
        login_btn = tk.Button(
            options_frame,
            text="Teacher Login",
            font=('Arial', 12, 'bold'),
            bg='#27ae60',
            fg='white',
            padx=20,
            pady=15,
            command=self.show_teacher_login_form,
            cursor='hand2'
        )
        login_btn.pack(side=tk.LEFT, padx=20)
        
        signup_btn = tk.Button(
            options_frame,
            text="Teacher Signup",
            font=('Arial', 12, 'bold'),
            bg='#f39c12',
            fg='white',
            padx=20,
            pady=15,
            command=self.show_teacher_signup_form,
            cursor='hand2'
        )
        signup_btn.pack(side=tk.LEFT, padx=20)

    def show_teacher_login_form(self):
        """Show teacher login form"""
        self.clear_window()
        self.create_header("Teacher Login", self.show_teacher_options)
        
        # Create main frame
        main_frame = tk.Frame(self.root, bg='#f0f0f0')
        main_frame.pack(expand=True, fill=tk.BOTH)
        
        # Center the form
        form_frame = tk.Frame(main_frame, bg='white', relief=tk.RAISED, bd=2)
        form_frame.place(relx=0.5, rely=0.5, anchor=tk.CENTER, width=400, height=300)
        
        tk.Label(form_frame, text="Teacher Login", font=('Arial', 16, 'bold'), bg='white').pack(pady=20)
        
        # Teacher ID
        tk.Label(form_frame, text="Teacher ID:", font=('Arial', 10), bg='white').pack(anchor=tk.W, padx=40)
        teacher_id_entry = tk.Entry(form_frame, font=('Arial', 10), width=30)
        teacher_id_entry.pack(pady=(5, 15), padx=40)
        
        # Password
        tk.Label(form_frame, text="Password:", font=('Arial', 10), bg='white').pack(anchor=tk.W, padx=40)
        password_entry = tk.Entry(form_frame, font=('Arial', 10), width=30, show='*')
        password_entry.pack(pady=(5, 20), padx=40)
        
        # Login button
        login_btn = tk.Button(
            form_frame,
            text="Login",
            font=('Arial', 12, 'bold'),
            bg='#27ae60',
            fg='white',
            command=lambda: self.teacher_login(teacher_id_entry.get(), password_entry.get()),
            cursor='hand2'
        )
        login_btn.pack(pady=10)

    def show_teacher_signup_form(self):
        """Show teacher signup form"""
        self.clear_window()
        self.create_header("Teacher Signup", self.show_teacher_options)
        
        # Create scrollable frame
        canvas = tk.Canvas(self.root, bg='#f0f0f0')
        scrollbar = ttk.Scrollbar(self.root, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg='#f0f0f0')
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Form frame
        form_frame = tk.Frame(scrollable_frame, bg='white', relief=tk.RAISED, bd=2)
        form_frame.pack(pady=50, padx=100, fill=tk.X)
        
        tk.Label(form_frame, text="Teacher Registration", font=('Arial', 16, 'bold'), bg='white').pack(pady=20)
        
        # Form fields
        fields = {}
        field_names = [
            ("College ID", "college_id"),
            ("Promo Code", "promo_code"),
            ("Teacher Name", "name"),
            ("Teacher ID (optional)", "teacher_id"),
            ("Department", "department"),
            ("Email", "email"),
            ("Password", "password")
        ]
        
        for label, field in field_names:
            tk.Label(form_frame, text=f"{label}:", font=('Arial', 10), bg='white').pack(anchor=tk.W, padx=40, pady=(10, 2))
            entry = tk.Entry(form_frame, font=('Arial', 10), width=40)
            if field == "password":
                entry.config(show='*')
            entry.pack(pady=(2, 5), padx=40)
            fields[field] = entry
        
        # Register button
        register_btn = tk.Button(
            form_frame,
            text="Register Teacher",
            font=('Arial', 12, 'bold'),
            bg='#f39c12',
            fg='white',
            command=lambda: self.teacher_register(fields),
            cursor='hand2'
        )
        register_btn.pack(pady=20)

    def teacher_login(self, teacher_id: str, password: str):
        """Handle teacher login"""
        if not teacher_id or not password:
            messagebox.showerror("Error", "Please fill all fields")
            return
            
        data = {
            "teacher_id": teacher_id,
            "password": password
        }
        
        result = self.make_request('POST', '/teachers/login/', data)
        
        if result['success']:
            login_data = result['data']
            self.access_token = login_data['access_token']
            self.user_type = "teacher"
            self.current_user = {
                'teacher_id': login_data['teacher_id'],
                'college_id': login_data['college_id'],
                'department': login_data['department'],
                'type': 'teacher'
            }
            messagebox.showinfo("Success", f"Welcome, Teacher {login_data['teacher_id']}!")
            self.show_teacher_dashboard()
        else:
            messagebox.showerror("Login Failed", result['error'])

    def teacher_register(self, fields: Dict):
        """Handle teacher registration"""
        data = {}
        for field, entry in fields.items():
            value = entry.get().strip()
            if field != "teacher_id" and not value:  # teacher_id is optional
                messagebox.showerror("Error", f"Please fill the {field} field")
                return
            if value:  # Only add non-empty values
                data[field] = value
        
        result = self.make_request('POST', '/teachers/signup/', data)
        
        if result['success']:
            teacher_data = result['data']
            messagebox.showinfo("Success", f"Teacher registered successfully!\nTeacher ID: {teacher_data['teacher_id']}")
            self.show_teacher_login_form()
        else:
            messagebox.showerror("Registration Failed", result['error'])

    def show_teacher_dashboard(self):
        """Show teacher dashboard"""
        self.clear_window()
        self.create_header(f"Teacher Dashboard - {self.current_user['teacher_id']} ({self.current_user['department']})")
        
        # Create notebook for tabs
        notebook = ttk.Notebook(self.root)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Student Approval Tab
        approval_frame = tk.Frame(notebook, bg='#f0f0f0')
        notebook.add(approval_frame, text="Student Approvals")
        self.create_student_approval_tab(approval_frame)
        
        # Notices Tab
        notices_frame = tk.Frame(notebook, bg='#f0f0f0')
        notebook.add(notices_frame, text="Create Notices")
        self.create_teacher_notices_tab(notices_frame)
        
        # Assignments Tab
        assignments_frame = tk.Frame(notebook, bg='#f0f0f0')
        notebook.add(assignments_frame, text="Assignments")
        self.create_assignments_tab(assignments_frame)
        
        # Exams Tab
        exams_frame = tk.Frame(notebook, bg='#f0f0f0')
        notebook.add(exams_frame, text="Exam Timetable")
        self.create_exams_tab(exams_frame)

    def create_student_approval_tab(self, parent):
        """Create student approval tab"""
        # Pending students section
        pending_frame = tk.LabelFrame(parent, text="Pending Student Approvals", font=('Arial', 10, 'bold'), bg='#f0f0f0')
        pending_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Students listbox with scrollbar
        list_frame = tk.Frame(pending_frame, bg='#f0f0f0')
        list_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        scrollbar = tk.Scrollbar(list_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.pending_students_listbox = tk.Listbox(list_frame, yscrollcommand=scrollbar.set)
        self.pending_students_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.pending_students_listbox.yview)
        
        # Action buttons
        btn_frame = tk.Frame(pending_frame, bg='#f0f0f0')
        btn_frame.pack(fill=tk.X, padx=10, pady=5)
        
        refresh_btn = tk.Button(btn_frame, text="Refresh", bg='#3498db', fg='white', command=self.refresh_pending_students)
        refresh_btn.pack(side=tk.LEFT, padx=5)
        
        approve_btn = tk.Button(btn_frame, text="Approve Selected", bg='#27ae60', fg='white', command=lambda: self.approve_student(True))
        approve_btn.pack(side=tk.LEFT, padx=5)
        
        reject_btn = tk.Button(btn_frame, text="Reject Selected", bg='#e74c3c', fg='white', command=lambda: self.approve_student(False))
        reject_btn.pack(side=tk.LEFT, padx=5)
        
        # Load initial data
        self.refresh_pending_students()

    def refresh_pending_students(self):
        """Refresh pending students list"""
        result = self.make_request('GET', '/teachers/pending-students/')
        
        if result['success']:
            self.pending_students_listbox.delete(0, tk.END)
            self.pending_students_data = result['data']
            
            for student in self.pending_students_data:
                display_text = f"{student['name']} ({student['register_number']}) - {student['department']} - Year {student['year']}"
                self.pending_students_listbox.insert(tk.END, display_text)
        else:
            messagebox.showerror("Error", f"Failed to load pending students: {result['error']}")

    def approve_student(self, approved: bool):
        """Approve or reject selected student"""
        selection = self.pending_students_listbox.curselection()
        if not selection:
            messagebox.showwarning("Warning", "Please select a student")
            return
            
        student = self.pending_students_data[selection[0]]
        action = "approve" if approved else "reject"
        
        if messagebox.askyesno("Confirm", f"Are you sure you want to {action} {student['name']}?"):
            data = {
                "register_number": student['register_number'],
                "approved": approved
            }
            
            result = self.make_request('PUT', '/teachers/students/approve/', data)
            
            if result['success']:
                action_text = "approved" if approved else "rejected"
                messagebox.showinfo("Success", f"Student {action_text} successfully!")
                self.refresh_pending_students()
            else:
                messagebox.showerror("Error", result['error'])

    def create_teacher_notices_tab(self, parent):
        """Create teacher notices tab"""
        # Create notice section
        add_frame = tk.LabelFrame(parent, text="Create Notice", font=('Arial', 10, 'bold'), bg='#f0f0f0')
        add_frame.pack(fill=tk.X, padx=10, pady=10)
        
        # Title
        tk.Label(add_frame, text="Title:", bg='#f0f0f0').pack(anchor=tk.W, padx=10)
        title_entry = tk.Entry(add_frame, width=50)
        title_entry.pack(anchor=tk.W, padx=10, pady=2)
        
        # Category
        tk.Label(add_frame, text="Category:", bg='#f0f0f0').pack(anchor=tk.W, padx=10, pady=(10, 2))
        category_var = tk.StringVar(value="general")
        category_combo = ttk.Combobox(add_frame, textvariable=category_var, values=["general", "urgent", "department"])
        category_combo.pack(anchor=tk.W, padx=10, pady=2)
        
        # Body
        tk.Label(add_frame, text="Message:", bg='#f0f0f0').pack(anchor=tk.W, padx=10, pady=(10, 2))
        body_text = scrolledtext.ScrolledText(add_frame, height=4, width=60)
        body_text.pack(anchor=tk.W, padx=10, pady=2)
        
        # Add button
        add_notice_btn = tk.Button(
            add_frame,
            text="Create Notice",
            bg='#9b59b6',
            fg='white',
            command=lambda: self.create_teacher_notice(title_entry.get(), body_text.get("1.0", tk.END), category_var.get())
        )
        add_notice_btn.pack(anchor=tk.W, padx=10, pady=10)

    def create_teacher_notice(self, title: str, body: str, category: str):
        """Create teacher notice"""
        if not title.strip() or not body.strip():
            messagebox.showerror("Error", "Please fill all fields")
            return
            
        data = {
            "title": title.strip(),
            "body": body.strip(),
            "category": category
        }
        
        result = self.make_request('POST', '/teachers/notices/', data)
        
        if result['success']:
            messagebox.showinfo("Success", "Notice created successfully!")
        else:
            messagebox.showerror("Error", result['error'])

    def create_assignments_tab(self, parent):
        """Create assignments management tab"""
        # Create assignment section
        add_frame = tk.LabelFrame(parent, text="Create Assignment", font=('Arial', 10, 'bold'), bg='#f0f0f0')
        add_frame.pack(fill=tk.X, padx=10, pady=10)
        
        # Title
        tk.Label(add_frame, text="Title:", bg='#f0f0f0').pack(anchor=tk.W, padx=10)
        title_entry = tk.Entry(add_frame, width=50)
        title_entry.pack(anchor=tk.W, padx=10, pady=2)
        
        # Department
        tk.Label(add_frame, text="Department:", bg='#f0f0f0').pack(anchor=tk.W, padx=10, pady=(10, 2))
        dept_entry = tk.Entry(add_frame, width=30)
        dept_entry.pack(anchor=tk.W, padx=10, pady=2)
        dept_entry.insert(0, self.current_user['department'])  # Pre-fill with teacher's department
        
        # Due date
        tk.Label(add_frame, text="Due Date (YYYY-MM-DD):", bg='#f0f0f0').pack(anchor=tk.W, padx=10, pady=(10, 2))
        due_date_entry = tk.Entry(add_frame, width=30)
        due_date_entry.pack(anchor=tk.W, padx=10, pady=2)
        
        # Description
        tk.Label(add_frame, text="Description:", bg='#f0f0f0').pack(anchor=tk.W, padx=10, pady=(10, 2))
        desc_text = scrolledtext.ScrolledText(add_frame, height=4, width=60)
        desc_text.pack(anchor=tk.W, padx=10, pady=2)
        
        # Add button
        add_assignment_btn = tk.Button(
            add_frame,
            text="Create Assignment",
            bg='#e67e22',
            fg='white',
            command=lambda: self.create_assignment(title_entry.get(), dept_entry.get(), 
                                                 due_date_entry.get(), desc_text.get("1.0", tk.END))
        )
        add_assignment_btn.pack(anchor=tk.W, padx=10, pady=10)

    def create_assignment(self, title: str, department: str, due_date: str, description: str):
        """Create new assignment"""
        if not all([title.strip(), department.strip(), due_date.strip(), description.strip()]):
            messagebox.showerror("Error", "Please fill all fields")
            return
            
        data = {
            "title": title.strip(),
            "department": department.strip(),
            "due_date": due_date.strip(),
            "description": description.strip()
        }
        
        result = self.make_request('POST', '/assignments/', data)
        
        if result['success']:
            messagebox.showinfo("Success", "Assignment created successfully!")
        else:
            messagebox.showerror("Error", result['error'])

    def create_exams_tab(self, parent):
        """Create exam timetable management tab"""
        # Create exam section
        add_frame = tk.LabelFrame(parent, text="Add Exam", font=('Arial', 10, 'bold'), bg='#f0f0f0')
        add_frame.pack(fill=tk.X, padx=10, pady=10)
        
        # Subject
        tk.Label(add_frame, text="Subject:", bg='#f0f0f0').pack(anchor=tk.W, padx=10)
        subject_entry = tk.Entry(add_frame, width=50)
        subject_entry.pack(anchor=tk.W, padx=10, pady=2)
        
        # Department
        tk.Label(add_frame, text="Department:", bg='#f0f0f0').pack(anchor=tk.W, padx=10, pady=(10, 2))
        dept_entry = tk.Entry(add_frame, width=30)
        dept_entry.pack(anchor=tk.W, padx=10, pady=2)
        dept_entry.insert(0, self.current_user['department'])  # Pre-fill with teacher's department
        
        # Date and time
        date_time_frame = tk.Frame(add_frame, bg='#f0f0f0')
        date_time_frame.pack(anchor=tk.W, padx=10, pady=5)
        
        tk.Label(date_time_frame, text="Exam Date (YYYY-MM-DD):", bg='#f0f0f0').pack(side=tk.LEFT)
        exam_date_entry = tk.Entry(date_time_frame, width=15)
        exam_date_entry.pack(side=tk.LEFT, padx=5)
        
        tk.Label(date_time_frame, text="Time:", bg='#f0f0f0').pack(side=tk.LEFT, padx=(20, 5))
        exam_time_entry = tk.Entry(date_time_frame, width=15)
        exam_time_entry.pack(side=tk.LEFT, padx=5)
        
        # Add button
        add_exam_btn = tk.Button(
            add_frame,
            text="Add Exam",
            bg='#8e44ad',
            fg='white',
            command=lambda: self.create_exam(subject_entry.get(), dept_entry.get(),
                                           exam_date_entry.get(), exam_time_entry.get())
        )
        add_exam_btn.pack(anchor=tk.W, padx=10, pady=10)

    def create_exam(self, subject: str, department: str, exam_date: str, exam_time: str):
        """Create new exam entry"""
        if not all([subject.strip(), department.strip(), exam_date.strip(), exam_time.strip()]):
            messagebox.showerror("Error", "Please fill all fields")
            return
            
        data = {
            "subject": subject.strip(),
            "department": department.strip(),
            "exam_date": exam_date.strip(),
            "exam_time": exam_time.strip()
        }
        
        result = self.make_request('POST', '/exams/', data)
        
        if result['success']:
            messagebox.showinfo("Success", "Exam added successfully!")
        else:
            messagebox.showerror("Error", result['error'])

    # ===== STUDENT FUNCTIONS =====
    
    def show_student_options(self):
        """Show student login/signup options"""
        self.clear_window()
        self.create_header("Student Portal", self.setup_main_window)
        
        content_frame = tk.Frame(self.root, bg='#f0f0f0')
        content_frame.pack(expand=True, fill=tk.BOTH, padx=50, pady=50)
        
        # Login/Signup options
        options_frame = tk.Frame(content_frame, bg='#f0f0f0')
        options_frame.pack()
        
        login_btn = tk.Button(
            options_frame,
            text="Student Login",
            font=('Arial', 12, 'bold'),
            bg='#e74c3c',
            fg='white',
            padx=20,
            pady=15,
            command=self.show_student_login_form,
            cursor='hand2'
        )
        login_btn.pack(side=tk.LEFT, padx=20)
        
        signup_btn = tk.Button(
            options_frame,
            text="Student Signup",
            font=('Arial', 12, 'bold'),
            bg='#34495e',
            fg='white',
            padx=20,
            pady=15,
            command=self.show_student_signup_form,
            cursor='hand2'
        )
        signup_btn.pack(side=tk.LEFT, padx=20)

    def show_student_login_form(self):
        """Show student login form"""
        self.clear_window()
        self.create_header("Student Login", self.show_student_options)
        
        # Create main frame
        main_frame = tk.Frame(self.root, bg='#f0f0f0')
        main_frame.pack(expand=True, fill=tk.BOTH)
        
        # Center the form
        form_frame = tk.Frame(main_frame, bg='white', relief=tk.RAISED, bd=2)
        form_frame.place(relx=0.5, rely=0.5, anchor=tk.CENTER, width=400, height=350)
        
        tk.Label(form_frame, text="Student Login", font=('Arial', 16, 'bold'), bg='white').pack(pady=20)
        
        # College ID
        tk.Label(form_frame, text="College ID:", font=('Arial', 10), bg='white').pack(anchor=tk.W, padx=40)
        college_id_entry = tk.Entry(form_frame, font=('Arial', 10), width=30)
        college_id_entry.pack(pady=(5, 15), padx=40)
        
        # Register Number
        tk.Label(form_frame, text="Register Number:", font=('Arial', 10), bg='white').pack(anchor=tk.W, padx=40)
        register_entry = tk.Entry(form_frame, font=('Arial', 10), width=30)
        register_entry.pack(pady=(5, 15), padx=40)
        
        # Password
        tk.Label(form_frame, text="Password:", font=('Arial', 10), bg='white').pack(anchor=tk.W, padx=40)
        password_entry = tk.Entry(form_frame, font=('Arial', 10), width=30, show='*')
        password_entry.pack(pady=(5, 20), padx=40)
        
        # Login button
        login_btn = tk.Button(
            form_frame,
            text="Login",
            font=('Arial', 12, 'bold'),
            bg='#e74c3c',
            fg='white',
            command=lambda: self.student_login(college_id_entry.get(), register_entry.get(), password_entry.get()),
            cursor='hand2'
        )
        login_btn.pack(pady=10)

    def show_student_signup_form(self):
        """Show student signup form"""
        self.clear_window()
        self.create_header("Student Signup", self.show_student_options)
        
        # Create scrollable frame
        canvas = tk.Canvas(self.root, bg='#f0f0f0')
        scrollbar = ttk.Scrollbar(self.root, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg='#f0f0f0')
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Form frame
        form_frame = tk.Frame(scrollable_frame, bg='white', relief=tk.RAISED, bd=2)
        form_frame.pack(pady=50, padx=100, fill=tk.X)
        
        tk.Label(form_frame, text="Student Registration", font=('Arial', 16, 'bold'), bg='white').pack(pady=20)
        
        # Form fields
        fields = {}
        field_names = [
            ("College ID", "college_id"),
            ("Student Name", "name"),
            ("Register Number", "register_number"),
            ("Year", "year"),
            ("Department", "department"),
            ("Password", "password")
        ]
        
        for label, field in field_names:
            tk.Label(form_frame, text=f"{label}:", font=('Arial', 10), bg='white').pack(anchor=tk.W, padx=40, pady=(10, 2))
            if field == "year":
                entry = ttk.Combobox(form_frame, values=["1", "2", "3", "4"], width=37)
            else:
                entry = tk.Entry(form_frame, font=('Arial', 10), width=40)
                if field == "password":
                    entry.config(show='*')
            entry.pack(pady=(2, 5), padx=40)
            fields[field] = entry
        
        # Register button
        register_btn = tk.Button(
            form_frame,
            text="Register Student",
            font=('Arial', 12, 'bold'),
            bg='#34495e',
            fg='white',
            command=lambda: self.student_register(fields),
            cursor='hand2'
        )
        register_btn.pack(pady=20)

    def student_login(self, college_id: str, register_number: str, password: str):
        """Handle student login"""
        if not college_id or not register_number or not password:
            messagebox.showerror("Error", "Please fill all fields")
            return
            
        data = {
            "college_id": college_id,
            "register_number": register_number,
            "password": password
        }
        
        result = self.make_request('POST', '/students/login/', data)
        
        if result['success']:
            login_data = result['data'](anchor=tk.W, padx=10, pady=2)
        
        # Description
        tk.Label(add_frame, text="Description:", bg='#f0f0f0').pack(anchor=tk.W, padx=10, pady=(10, 2))
        desc_text = scrolledtext.ScrolledText(add_frame, height=4, width=60)
        desc_text.pack(anchor=tk.W, padx=10, pady=2)
        
        # Add button
        add_btn = tk.Button(
            add_frame,
            text="Add Detail",
            bg='#27ae60',
            fg='white',
            command=lambda: self.add_general_detail(type_var.get(), title_entry.get(), desc_text.get("1.0", tk.END))
        )
        add_btn.pack(anchor=tk.W, padx=10, pady=10)
        
        # List existing details
        list_frame = tk.LabelFrame(parent, text="Existing Details", font=('Arial', 10, 'bold'), bg='#f0f0f0')
        list_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Details listbox
        self.details_listbox = tk.Listbox(list_frame, height=10)
        self.details_listbox.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Refresh and delete buttons
        btn_frame = tk.Frame(list_frame, bg='#f0f0f0')
        btn_frame.pack(fill=tk.X, padx=10, pady=5)
        
        refresh_btn = tk.Button(btn_frame, text="Refresh", bg='#3498db', fg='white', command=self.refresh_general_details)
        refresh_btn.pack(side=tk.LEFT, padx=5)
        
        delete_btn = tk.Button(btn_frame, text="Delete Selected", bg='#e74c3c', fg='white', command=self.delete_general_detail)
        delete_btn.pack(side=tk.LEFT, padx=5)
        
        # Load initial data
        self.refresh_general_details()

    def add_general_detail(self, detail_type: str, title: str, description: str):
        """Add a new general detail"""
        if not title.strip() or not description.strip():
            messagebox.showerror("Error", "Please fill all fields")
            return
            
        data = {
            "type": detail_type,
            "title": title.strip(),
            "description": description.strip()
        }
        
        result = self.make_request('POST', '/admin/general-details/', data)
        
        if result['success']:
            messagebox.showinfo("Success", "Detail added successfully!")
            self.refresh_general_details()
        else:
            messagebox.showerror("Error", result['error'])

    def refresh_general_details(self):
        """Refresh the general details list"""
        result = self.make_request('GET', '/admin/general-details/')
        
        if result['success']:
            self.details_listbox.delete(0, tk.END)
            self.general_details_data = result['data']
            
            for detail in self.general_details_data:
                display_text = f"[{detail['type'].upper()}] {detail['title']}"
                self.details_listbox.insert(tk.END, display_text)
        else:
            messagebox.showerror("Error", f"Failed to load details: {result['error']}")

    def delete_general_detail(self):
        """Delete selected general detail"""
        selection = self.details_listbox.curselection()
        if not selection:
            messagebox.showwarning("Warning", "Please select a detail to delete")
            return
            
        detail = self.general_details_data[selection[0]]
        
        if messagebox.askyesno("Confirm", f"Delete '{detail['title']}'?"):
            result = self.make_request('DELETE', f"/admin/general-details/{detail['id']}")
            
            if result['success']:
                messagebox.showinfo("Success", "Detail deleted successfully!")
                self.refresh_general_details()
            else:
                messagebox.showerror("Error", result['error'])

    def create_timings_tab(self, parent):
        """Create college timings management tab"""
        # Add timing section
        add_frame = tk.LabelFrame(parent, text="Add College Timing", font=('Arial', 10, 'bold'), bg='#f0f0f0')
        add_frame.pack(fill=tk.X, padx=10, pady=10)
        
        # Day
        tk.Label(add_frame, text="Day:", bg='#f0f0f0').pack(anchor=tk.W, padx=10)
        day_var = tk.StringVar(value="Monday")
        day_combo = ttk.Combobox(add_frame, textvariable=day_var, 
                                values=["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"])
        day_combo.pack(anchor=tk.W, padx=10, pady=2)
        
        # Time inputs
        time_frame = tk.Frame(add_frame, bg='#f0f0f0')
        time_frame.pack(anchor=tk.W, padx=10, pady=5)
        
        tk.Label(time_frame, text="Start Time:", bg='#f0f0f0').pack(side=tk.LEFT)
        start_time_entry = tk.Entry(time_frame, width=10)
        start_time_entry.pack(side=tk.LEFT, padx=5)
        
        tk.Label(time_frame, text="End Time:", bg='#f0f0f0').pack(side=tk.LEFT, padx=(10, 0))
        end_time_entry = tk.Entry(time_frame, width=10)
        end_time_entry.pack(side=tk.LEFT, padx=5)
        
        # Description
        tk.Label(add_frame, text="Description (optional):", bg='#f0f0f0').pack(anchor=tk.W, padx=10, pady=(10, 2))
        desc_entry = tk.Entry(add_frame, width=50)
        desc_entry.pack(anchor=tk.W, padx=10, pady=2)
        
        # Add button
        add_btn = tk.Button(
            add_frame,
            text="Add Timing",
            bg='#27ae60',
            fg='white',
            command=lambda: self.add_timing(day_var.get(), start_time_entry.get(), 
                                          end_time_entry.get(), desc_entry.get())
        )
        add_btn.pack(anchor=tk.W, padx=10, pady=10)
        
        # List timings
        list_frame = tk.LabelFrame(parent, text="Current Timings", font=('Arial', 10, 'bold'), bg='#f0f0f0')
        list_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        self.timings_listbox = tk.Listbox(list_frame, height=8)
        self.timings_listbox.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Refresh and delete buttons
        btn_frame = tk.Frame(list_frame, bg='#f0f0f0')
        btn_frame.pack(fill=tk.X, padx=10, pady=5)
        
        refresh_btn = tk.Button(btn_frame, text="Refresh", bg='#3498db', fg='white', command=self.refresh_timings)
        refresh_btn.pack(side=tk.LEFT, padx=5)
        
        delete_btn = tk.Button(btn_frame, text="Delete Selected", bg='#e74c3c', fg='white', command=self.delete_timing)
        delete_btn.pack(side=tk.LEFT, padx=5)
        
        # Load initial data
        self.refresh_timings()

    def add_timing(self, day: str, start_time: str, end_time: str, description: str):
        """Add a new timing"""
        if not day or not start_time or not end_time:
            messagebox.showerror("Error", "Please fill required fields")
            return
            
        data = {
            "day": day,
            "start_time": start_time.strip(),
            "end_time": end_time.strip(),
            "description": description.strip() if description else None
        }
        
        result = self.make_request('POST', '/admin/college-timings/', data)
        
        if result['success']:
            messagebox.showinfo("Success", "Timing added successfully!")
            self.refresh_timings()
        else:
            messagebox.showerror("Error", result['error'])

    def refresh_timings(self):
        """Refresh the timings list"""
        result = self.make_request('GET', '/admin/college-timings/')
        
        if result['success']:
            self.timings_listbox.delete(0, tk.END)
            self.timings_data = result['data']
            
            for timing in self.timings_data:
                display_text = f"{timing['day']}: {timing['start_time']} - {timing['end_time']}"
                if timing['description']:
                    display_text += f" ({timing['description']})"
                self.timings_listbox.insert(tk.END, display_text)
        else:
            messagebox.showerror("Error", f"Failed to load timings: {result['error']}")

    def delete_timing(self):
        """Delete selected timing"""
        selection = self.timings_listbox.curselection()
        if not selection:
            messagebox.showwarning("Warning", "Please select a timing to delete")
            return
            
        timing = self.timings_data[selection[0]]
        
        if messagebox.askyesno("Confirm", f"Delete timing for {timing['day']}?"):
            result = self.make_request('DELETE', f"/admin/college-timings/{timing['id']}")
            
            if result['success']:
                messagebox.showinfo("Success", "Timing deleted successfully!")
                self.refresh_timings()
            else:
                messagebox.showerror("Error", result['error'])

    def create_promo_tab(self, parent):
        """Create promo code generation tab"""
        # Generate promo code section
        gen_frame = tk.LabelFrame(parent, text="Generate Promo Code", font=('Arial', 10, 'bold'), bg='#f0f0f0')
        gen_frame.pack(fill=tk.X, padx=10, pady=10)
        
        tk.Label(gen_frame, text="Validity Hours:", bg='#f0f0f0').pack(anchor=tk.W, padx=10)
        hours_var = tk.StringVar(value="24")
        hours_entry = tk.Entry(gen_frame, textvariable=hours_var, width=10)
        hours_entry.pack(anchor=tk.W, padx=10, pady=2)
        
        generate_btn = tk.Button(
            gen_frame,
            text="Generate New Promo Code",
            bg='#f39c12',
            fg='white',
            font=('Arial', 10, 'bold'),
            command=lambda: self.generate_promo_code(int(hours_var.get()) if hours_var.get().isdigit() else 24)
        )
        generate_btn.pack(anchor=tk.W, padx=10, pady=10)
        
        # Display area for generated codes
        display_frame = tk.LabelFrame(parent, text="Generated Promo Code", font=('Arial', 10, 'bold'), bg='#f0f0f0')
        display_frame.pack(fill=tk.X, padx=10, pady=10)
        
        self.promo_display = scrolledtext.ScrolledText(display_frame, height=6, width=60, state=tk.DISABLED)
        self.promo_display.pack(padx=10, pady=10)

    def generate_promo_code(self, hours: int):
        """Generate a new promo code"""
        # Get college internal ID from current user data
        college_result = self.make_request('GET', f"/colleges/{self.current_user['college_id']}/notices/")
        if not college_result['success']:
            messagebox.showerror("Error", "Failed to verify college information")
            return
            
        # We need to get the internal college ID - this is a limitation in the current API design
        # For now, we'll assume the college ID passed during login contains the internal ID
        # In a real implementation, the login response should include the internal ID
        
        data = {"hours_valid": hours}
        
        # This endpoint expects the internal college ID, not the college_id string
        # We'll need to modify this based on your actual API implementation
        messagebox.showinfo("Info", "Promo code generation requires internal college ID. Please check API implementation.")

    def create_admin_notices_tab(self, parent):
        """Create admin notices tab"""
        # Add notice section
        add_frame = tk.LabelFrame(parent, text="Create College Notice", font=('Arial', 10, 'bold'), bg='#f0f0f0')
        add_frame.pack(fill=tk.X, padx=10, pady=10)
        
        # Title
        tk.Label(add_frame, text="Title:", bg='#f0f0f0').pack(anchor=tk.W, padx=10)
        title_entry = tk.Entry(add_frame, width=50)
        title_entry.pack
