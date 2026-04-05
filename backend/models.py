from datetime import datetime
from .extensions import db

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    subjects = db.relationship('Subject', backref='owner', lazy=True)

class Subject(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    target_hours = db.Column(db.Integer, default=0)
    deadline = db.Column(db.Date, nullable=True) # Check: Is this a Date? Yes.
    difficulty = db.Column(db.Integer, default=1) # 1 to 5
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    # In Subject class:
sessions = db.relationship('StudySession', backref='subject_ref', cascade="all, delete-orphan", lazy=True)

class StudySession(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    hours_studied = db.Column(db.Float, nullable=False)
    date = db.Column(db.DateTime, default=datetime.utcnow) # Automatically adds the time
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    subject_id = db.Column(db.Integer, db.ForeignKey('subject.id'), nullable=False)