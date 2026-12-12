from datetime import datetime, timezone
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin

db = SQLAlchemy()

class Timestamp:
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)

class User(UserMixin, Timestamp, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(180), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(20), nullable=False, default='student')
    active = db.Column(db.Boolean, default=True, nullable=False)
    __table_args__ = (db.CheckConstraint("role IN ('student','teacher','admin')"),)
    @property
    def is_active(self): return self.active

class StudentProfile(Timestamp, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), unique=True, nullable=False)
    student_code = db.Column(db.String(30), unique=True, nullable=False)
    teacher_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    course = db.Column(db.String(100), default='Computer Science')
    semester = db.Column(db.Integer, default=1)
    interests = db.Column(db.Text, default='')
    skills = db.Column(db.Text, default='')
    background = db.Column(db.Text, default='')
    industry = db.Column(db.String(100), default='')
    goals = db.Column(db.Text, default='')
    projects = db.Column(db.Text, default='')
    preferred_career = db.Column(db.String(100), default='')
    user = db.relationship('User', foreign_keys=[user_id])

class TeacherProfile(Timestamp, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), unique=True, nullable=False)
    department = db.Column(db.String(100), default='Career Services')

class Course(Timestamp, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    college = db.Column(db.String(120), nullable=False)
    field = db.Column(db.String(100), nullable=False)
    minimum_marks = db.Column(db.Float, nullable=False)
    description = db.Column(db.Text, default='')
    sample = db.Column(db.Boolean, default=True, nullable=False)

class Admission(Timestamp, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    course_id = db.Column(db.Integer, db.ForeignKey('course.id'), nullable=False)
    procedure = db.Column(db.Text, nullable=False)
    documents = db.Column(db.Text, nullable=False)
    scholarship = db.Column(db.Text, nullable=False)

class AcademicRecord(Timestamp, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('student_profile.id'), nullable=False)
    subject = db.Column(db.String(100), nullable=False)
    semester = db.Column(db.Integer, nullable=False, default=1)
    marks = db.Column(db.Float, nullable=False)
    internal = db.Column(db.Float, nullable=False)
    feedback = db.Column(db.Text, default='')
    __table_args__ = (db.CheckConstraint('marks >= 0 AND marks <= 100'), db.CheckConstraint('internal >= 0 AND internal <= 100'))

class Attendance(Timestamp, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    record_id = db.Column(db.Integer, db.ForeignKey('academic_record.id'), unique=True, nullable=False)
    percentage = db.Column(db.Float, nullable=False)
    __table_args__ = (db.CheckConstraint('percentage >= 0 AND percentage <= 100'),)

class Assignment(Timestamp, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    record_id = db.Column(db.Integer, db.ForeignKey('academic_record.id'), unique=True, nullable=False)
    completion = db.Column(db.Float, nullable=False)
    __table_args__ = (db.CheckConstraint('completion >= 0 AND completion <= 100'),)

class CareerProfile(Timestamp, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), unique=True, nullable=False)
    skills = db.Column(db.Text, nullable=False)
    description = db.Column(db.Text, nullable=False)
    resource = db.Column(db.String(300), nullable=False)

class StudentSkill(Timestamp, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('student_profile.id'), nullable=False)
    name = db.Column(db.String(100), nullable=False)

# Private module results use dedicated tables, each linked to the authenticated owner.
class OwnedResult(Timestamp):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False, index=True)
    data = db.Column(db.JSON, nullable=False)

class ResumeAnalysis(OwnedResult, db.Model): pass
class PerformancePrediction(OwnedResult, db.Model): pass
class CareerRecommendation(OwnedResult, db.Model): pass
class LearningPath(OwnedResult, db.Model): pass
class InterviewSession(OwnedResult, db.Model): pass
class ChatHistory(OwnedResult, db.Model): pass

class LearningTask(Timestamp, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    path_id = db.Column(db.Integer, db.ForeignKey('learning_path.id'), nullable=False)
    title = db.Column(db.String(250), nullable=False)
    week = db.Column(db.Integer, nullable=False)
    day = db.Column(db.Integer, nullable=False)
    done = db.Column(db.Boolean, nullable=False, default=False)

class InterviewAnswer(Timestamp, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    session_id = db.Column(db.Integer, db.ForeignKey('interview_session.id'), nullable=False)
    question_index = db.Column(db.Integer, nullable=False)
    answer = db.Column(db.Text, nullable=False)
    evaluation = db.Column(db.JSON, nullable=False)
    __table_args__ = (db.UniqueConstraint('session_id', 'question_index'),)

class Notification(OwnedResult, db.Model): pass
class ActivityLog(OwnedResult, db.Model): pass
