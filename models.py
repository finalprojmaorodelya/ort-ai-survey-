from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()


class School(db.Model):
    __tablename__ = 'schools'

    school_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    ort_symbol = db.Column(db.Integer, nullable=False)
    school_name = db.Column(db.String(200), nullable=False)
    surveys = db.relationship('Survey', backref='school', lazy=True)

    def __repr__(self):
        return f'<School {self.school_name}>'


class Question(db.Model):
    __tablename__ = 'questions'

    question_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    question_text = db.Column(db.String(500), nullable=False)
    category = db.Column(db.String(100), nullable=False)
    question_type = db.Column(db.String(20), nullable=False)  # 'numeric' or 'text'
    answers = db.relationship('SurveyAnswer', backref='question', lazy=True)

    def __repr__(self):
        return f'<Question {self.question_id}: {self.question_text[:40]}>'


class Survey(db.Model):
    __tablename__ = 'surveys'

    survey_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    school_id = db.Column(db.Integer, db.ForeignKey('schools.school_id'), nullable=False)
    quarter = db.Column(db.String(10), nullable=False)  # e.g. Q325
    submitted_at = db.Column(db.DateTime, nullable=False, default=datetime.now)
    answers = db.relationship('SurveyAnswer', backref='survey', lazy=True)

    def __repr__(self):
        return f'<Survey {self.survey_id} - {self.quarter}>'


class SurveyAnswer(db.Model):
    __tablename__ = 'survey_answers'

    answer_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    survey_id = db.Column(db.Integer, db.ForeignKey('surveys.survey_id'), nullable=False)
    question_id = db.Column(db.Integer, db.ForeignKey('questions.question_id'), nullable=False)
    numeric_answer = db.Column(db.Integer, nullable=True)
    text_answer = db.Column(db.Text, nullable=True)

    def __repr__(self):
        return f'<SurveyAnswer survey={self.survey_id} q={self.question_id}>'


class User(db.Model):
    __tablename__ = 'users'

    user_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    username = db.Column(db.String(100), nullable=False, unique=True)
    user_type = db.Column(db.String(20), nullable=False)  # 'מנהל' or 'עובד מטה'
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.now)

    def __repr__(self):
        return f'<User {self.username} ({self.user_type})>'
