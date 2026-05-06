from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    name = db.Column(db.String(100))
    phone = db.Column(db.String(20))
    experience = db.Column(db.String(50))
    patients_count = db.Column(db.Integer, default=0)
    scans_count = db.Column(db.Integer, default=0)

class Patient(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.String(50), unique=True, nullable=False)
    name = db.Column(db.String(100))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.String(20), default="Active") # Active, Archived

class Analysis(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.String(50), nullable=False)
    date = db.Column(db.DateTime, default=datetime.utcnow)
    shade = db.Column(db.String(10))
    confidence = db.Column(db.Integer)
    cervical = db.Column(db.String(10))
    middle = db.Column(db.String(10))
    incisal = db.Column(db.String(10))
    alternatives = db.Column(db.String(200)) # Stored as comma-separated string
    notes = db.Column(db.Text)
    image_path = db.Column(db.String(200))

class SupportTicket(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    email = db.Column(db.String(100))
    message = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
