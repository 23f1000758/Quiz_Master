from controllers.database import db
from datetime import datetime
from flask_login import UserMixin


class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    full_name = db.Column(db.String(120))
    qualification = db.Column(db.String(120))
    date_of_birth = db.Column(db.Date)
    is_admin = db.Column(db.Boolean, default=False)

    def __repr__(self):
        return f"<User {self.username}>"


class Subject(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), unique=True, nullable=False)
    description = db.Column(db.Text)

    def __repr__(self):
        return f"<Subject {self.name}>"


class Chapter(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    description = db.Column(db.Text)
    subject_id = db.Column(db.Integer, db.ForeignKey("subject.id"), nullable=False)
    subject = db.relationship("Subject", backref=db.backref("chapters", lazy=True))

    def __repr__(self):
        return f"<Chapter {self.name}>"


class Quiz(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)  # ➕ Quiz name added
    chapter_id = db.Column(db.Integer, db.ForeignKey("chapter.id"), nullable=False)
    date = db.Column(db.DateTime, default=datetime.utcnow)
    duration = db.Column(db.Integer)  # Duration in minutes

    chapter = db.relationship("Chapter", backref=db.backref("quizzes", lazy=True))

    def __repr__(self):
        return f"<Quiz {self.name}>"

class Question(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    quiz_id = db.Column(db.Integer, db.ForeignKey("quiz.id"), nullable=False)
    question_text = db.Column(db.Text, nullable=False)
    correct_option = db.Column(db.Integer)
    quiz = db.relationship("Quiz", backref=db.backref("questions", lazy=True))

    def __repr__(self):
        return f"<Question {self.id}>"


class Option(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    question_id = db.Column(db.Integer, db.ForeignKey("question.id"), nullable=False)
    option_text = db.Column(db.String(200), nullable=False)
    question = db.relationship("Question", backref=db.backref("options", lazy=True))

    def __repr__(self):
        return f"<Option {self.id}>"


class Score(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    quiz_id = db.Column(db.Integer, db.ForeignKey("quiz.id"), nullable=False)
    score = db.Column(db.Integer, nullable=False)
    date_taken = db.Column(db.DateTime)

    user = db.relationship("User", backref=db.backref("scores", lazy=True))
    quiz = db.relationship("Quiz", backref=db.backref("scores", lazy=True))

    def __repr__(self):
        return f"<Score {self.score} for User {self.user_id} on Quiz {self.quiz_id}>"
    
def create_admin_user():
    from controllers.database import db
    from models.model import User

    admin = User.query.filter_by(username="admin@example.com").first()
    if not admin:
        new_admin = User(
            username="admin@example.com",
            password="adminpass",  # You should hash this
            full_name="Admin",
            is_admin=True,
        )
        db.session.add(new_admin)
        db.session.commit()