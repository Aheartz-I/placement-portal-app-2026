from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()


class Admin(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(100), nullable=False)


class Company(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(100), nullable=False)
    industry = db.Column(db.String(150))
    is_approved = db.Column(db.Boolean, default=False)
    is_active = db.Column(db.Boolean, default=True)

    drives = db.relationship('Drive', backref='company', lazy=True)


class Student(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(100), nullable=False)
    department = db.Column(db.String(150))
    skills = db.Column(db.Text)
    resume_filename = db.Column(db.String(200))
    is_active = db.Column(db.Boolean, default=True)

    applications = db.relationship('Application', backref='student', lazy=True)


class Drive(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    drive_name = db.Column(db.String(150), nullable=False)
    job_title = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text)

    required_skills = db.Column(db.Text)
    experience_required = db.Column(db.String(100))

    salary = db.Column(db.String(100))
    location = db.Column(db.String(150))
    
    status = db.Column(db.String(50), default="Active")
    is_approved = db.Column(db.Boolean, default=False)

    company_id = db.Column(db.Integer, db.ForeignKey('company.id'), nullable=False)

    applications = db.relationship('Application', backref='drive', lazy=True)


class Application(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    status = db.Column(db.String(50), default="Applied")
    applied_on = db.Column(db.DateTime, default=datetime.utcnow)

    student_id = db.Column(db.Integer, db.ForeignKey('student.id'), nullable=False)
    drive_id = db.Column(db.Integer, db.ForeignKey('drive.id'), nullable=False)


class Placement(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    placement_status = db.Column(db.String(50))
    placed_on = db.Column(db.DateTime)

    application_id = db.Column(db.Integer, db.ForeignKey('application.id'), nullable=False)