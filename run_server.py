#!/usr/bin/env python3
"""
College Buddy API Server
Run this script to start the College Buddy API server
"""

import os
import sys
import uvicorn
from pathlib import Path

# Add current directory to Python path
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir))

def main():
    """Main function to run the server"""
    print("🎓 Starting College Buddy API Server...")
    print("=" * 50)
    
    # Check if all required files exist
    required_files = [
        "main.py",
        "models.py", 
        "schemas.py",
        "crud.py",
        "auth.py",
        "database.py",
        "config.py"
    ]
    
    missing_files = []
    for file in required_files:
        if not Path(file).exists():
            missing_files.append(file)
    
    if missing_files:
        print(f"❌ Missing required files: {', '.join(missing_files)}")
        print("Please ensure all files are in the current directory.")
        return
    
    print("✅ All required files found")
    print("📊 Creating database tables...")
    
    try:
        # Import main app to create tables
        from main import app
        print("✅ Database tables created successfully")
        
        print("\n🚀 Server Configuration:")
        print(f"   • Host: 0.0.0.0")
        print(f"   • Port: 8000") 
        print(f"   • Environment: Development")
        print(f"   • Auto-reload: Enabled")
        
        print(f"\n🌐 Access URLs:")
        print(f"   • Main Interface: http://localhost:8000/")
        print(f"   • API Documentation: http://localhost:8000/docs")
        print(f"   • Alternative Docs: http://localhost:8000/redoc")
        print(f"   • Health Check: http://localhost:8000/health")
        
        print(f"\n📝 API Endpoints Overview:")
        print(f"   👨‍💼 Admin:")
        print(f"      - POST /admin/colleges/ (Register College)")
        print(f"      - POST /admin/login/ (Admin Login)")
        print(f"      - POST /admin/colleges/{{id}}/promocode/ (Generate Promo)")
        print(f"   👩‍🏫 Teacher:")
        print(f"      - POST /teachers/signup/ (Teacher Signup)")
        print(f"      - POST /teachers/login/ (Teacher Login)")
        print(f"      - GET /teachers/pending-students/ (View Pending)")
        print(f"   👨‍🎓 Student:")
        print(f"      - POST /students/signup/ (Student Signup)")
        print(f"      - POST /students/login/ (Student Login)")
        
        print("\n" + "=" * 50)
        print("🎉 Starting server... Press Ctrl+C to stop")
        print("=" * 50)
        
        # Run the server
        uvicorn.run(
            "main:app",
            host="0.0.0.0",
            port=8000,
            reload=True,
            reload_dirs=[str(current_dir)],
            log_level="info"
        )
        
    except KeyboardInterrupt:
        print("\n\n👋 Server stopped by user")
    except ImportError as e:
        print(f"❌ Import error: {e}")
        print("Please ensure all dependencies are installed:")
        print("pip install fastapi uvicorn sqlalchemy passlib python-jose python-multipart email-validator")
    except Exception as e:
        print(f"❌ Error starting server: {e}")
        print("Please check your configuration and try again.")

if __name__ == "__main__":
    main()
