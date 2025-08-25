from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from database import Base, engine
import models

# Create tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="College Buddy API")

# CORS setup
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # later replace * with your frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def root():
    return {"message": "College Buddy Backend Running!"}
