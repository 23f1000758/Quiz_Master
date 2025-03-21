from controllers.database import db
from models.model import User, Subject, Chapter, Quiz, Question, Option, Score
from datetime import datetime, date
from flask import Flask

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///quiz.sqlite3"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.secret_key = "super-secret"
db.init_app(app)

with app.app_context():
    db.create_all()

    # Seed Users
    user1 = User(
        username="john_doe",
        password="pass123",
        full_name="John Doe",
        qualification="B.Sc",
        date_of_birth=date(1998, 5, 15),
    )
    user2 = User(
        username="jane_smith",
        password="pass456",
        full_name="Jane Smith",
        qualification="M.Sc",
        date_of_birth=date(1995, 7, 22),
    )
    db.session.add_all([user1, user2])

    # Seed Subjects
    subject1 = Subject(name="Mathematics", description="Basic math concepts")
    subject2 = Subject(name="Science", description="General science knowledge")
    db.session.add_all([subject1, subject2])
    db.session.flush()  # Ensure IDs are populated

    # Seed Chapters
    chapter1 = Chapter(
        name="Algebra", description="Equations and variables", subject_id=subject1.id
    )
    chapter2 = Chapter(
        name="Physics", description="Laws of motion", subject_id=subject2.id
    )
    db.session.add_all([chapter1, chapter2])
    db.session.flush()

    # Seed Quizzes
    quiz1 = Quiz(name="Algebra Quiz 1", chapter_id=chapter1.id, duration=20)
    quiz2 = Quiz(name="Physics Quiz 1", chapter_id=chapter2.id, duration=25)
    db.session.add_all([quiz1, quiz2])
    db.session.flush()

    # Seed Questions and Options
    question1 = Question(
        quiz_id=quiz1.id, question_text="What is 2+2?", correct_option=1
    )
    db.session.add(question1)
    db.session.flush()
    options_q1 = [
        Option(question_id=question1.id, option_text="4"),
        Option(question_id=question1.id, option_text="3"),
        Option(question_id=question1.id, option_text="5"),
        Option(question_id=question1.id, option_text="6"),
    ]
    db.session.add_all(options_q1)

    question2 = Question(
        quiz_id=quiz2.id, question_text="Who discovered gravity?", correct_option=2
    )
    db.session.add(question2)
    db.session.flush()
    options_q2 = [
        Option(question_id=question2.id, option_text="Einstein"),
        Option(question_id=question2.id, option_text="Newton"),
        Option(question_id=question2.id, option_text="Tesla"),
        Option(question_id=question2.id, option_text="Edison"),
    ]
    db.session.add_all(options_q2)

    # Seed Scores
    score1 = Score(
        user_id=user1.id, quiz_id=quiz1.id, score=8, date_taken=datetime.utcnow()
    )
    score2 = Score(
        user_id=user2.id, quiz_id=quiz2.id, score=7, date_taken=datetime.utcnow()
    )
    db.session.add_all([score1, score2])

    db.session.commit()
    print("✅ Sample data seeded successfully.")
