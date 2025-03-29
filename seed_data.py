from controllers.database import db
from models.model import (
    User,
    Subject,
    Chapter,
    Quiz,
    Question,
    Option,
    Score,
    UserAnswer,
)
from werkzeug.security import generate_password_hash
from datetime import datetime
from flask import Flask

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///quiz.db"  # Adjust DB path if needed
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
db.init_app(app)


def insert_data():
    with app.app_context():
        db.create_all()  # Ensure tables exist

        # Create an admin user
        admin = User.query.filter_by(username="admin@example.com").first()
        if not admin:
            admin = User(
                username="admin@example.com",
                password=generate_password_hash("adminpass"),
                full_name="Admin User",
                is_admin=True,
            )
            db.session.add(admin)

        # Create normal users
        users = [
            User(
                username="user1@example.com",
                password=generate_password_hash("userpass"),
                full_name="User One",
            ),
            User(
                username="user2@example.com",
                password=generate_password_hash("userpass"),
                full_name="User Two",
            ),
            User(
                username="user3@example.com",
                password=generate_password_hash("userpass"),
                full_name="User Three",
            ),
            User(
                username="user4@example.com",
                password=generate_password_hash("userpass"),
                full_name="User Four",
            ),
        ]
        db.session.add_all(users)

        # Create subjects
        subjects = [
            Subject(
                name="Mathematics", description="Mathematical concepts and principles"
            ),
            Subject(name="Science", description="General science topics"),
            Subject(name="History", description="World history and important events"),
            Subject(
                name="Computer Science",
                description="Programming, algorithms, and computing principles",
            ),
        ]
        db.session.add_all(subjects)

        # Create chapters
        chapters = [
            Chapter(
                name="Algebra",
                description="Basic Algebra concepts",
                subject=subjects[0],
            ),
            Chapter(
                name="Geometry",
                description="Angles, shapes, and theorems",
                subject=subjects[0],
            ),
            Chapter(
                name="Physics",
                description="Fundamentals of physics",
                subject=subjects[1],
            ),
            Chapter(
                name="Biology",
                description="The study of living organisms",
                subject=subjects[1],
            ),
            Chapter(
                name="Ancient Civilizations",
                description="Greek, Roman, and Egyptian history",
                subject=subjects[2],
            ),
            Chapter(
                name="Programming Basics",
                description="Introduction to Python and programming logic",
                subject=subjects[3],
            ),
        ]
        db.session.add_all(chapters)

        # Create quizzes
        quizzes = [
            Quiz(name="Algebra Quiz", chapter=chapters[0], duration=30),
            Quiz(name="Geometry Quiz", chapter=chapters[1], duration=25),
            Quiz(name="Physics Quiz", chapter=chapters[2], duration=30),
            Quiz(name="Biology Quiz", chapter=chapters[3], duration=25),
            Quiz(name="Ancient History Quiz", chapter=chapters[4], duration=35),
            Quiz(name="Python Basics Quiz", chapter=chapters[5], duration=40),
        ]
        db.session.add_all(quizzes)

        # Create questions and options
        questions = [
            Question(quiz=quizzes[0], question_text="What is 2 + 2?"),
            Question(quiz=quizzes[0], question_text="Solve for x: 3x = 12"),
            Question(
                quiz=quizzes[1],
                question_text="What is the sum of angles in a triangle?",
            ),
            Question(quiz=quizzes[2], question_text="What is the unit of force?"),
            Question(
                quiz=quizzes[3],
                question_text="Which organ is responsible for pumping blood?",
            ),
            Question(
                quiz=quizzes[4], question_text="Who was the first emperor of Rome?"
            ),
            Question(
                quiz=quizzes[5],
                question_text="What is the output of print(2 ** 3) in Python?",
            ),
        ]
        db.session.add_all(questions)

        options = [
            # Algebra Quiz
            Option(option_text="3", question=questions[0]),
            Option(option_text="4", question=questions[0], is_correct=True),
            Option(option_text="5", question=questions[0]),
            Option(option_text="2", question=questions[1]),
            Option(option_text="3", question=questions[1]),
            Option(option_text="4", question=questions[1], is_correct=True),
            # Geometry Quiz
            Option(option_text="90°", question=questions[2]),
            Option(option_text="180°", question=questions[2], is_correct=True),
            Option(option_text="360°", question=questions[2]),
            # Physics Quiz
            Option(option_text="Newton", question=questions[3], is_correct=True),
            Option(option_text="Joule", question=questions[3]),
            Option(option_text="Watt", question=questions[3]),
            # Biology Quiz
            Option(option_text="Lungs", question=questions[4]),
            Option(option_text="Heart", question=questions[4], is_correct=True),
            Option(option_text="Liver", question=questions[4]),
            # History Quiz
            Option(option_text="Julius Caesar", question=questions[5]),
            Option(option_text="Augustus", question=questions[5], is_correct=True),
            Option(option_text="Nero", question=questions[5]),
            # Python Quiz
            Option(option_text="8", question=questions[6], is_correct=True),
            Option(option_text="6", question=questions[6]),
            Option(option_text="4", question=questions[6]),
        ]
        db.session.add_all(options)

        # Create scores
        scores = [
            Score(
                user=users[0], quiz=quizzes[0], score=80, date_taken=datetime.utcnow()
            ),
            Score(
                user=users[1], quiz=quizzes[1], score=70, date_taken=datetime.utcnow()
            ),
            Score(
                user=users[2], quiz=quizzes[2], score=90, date_taken=datetime.utcnow()
            ),
            Score(
                user=users[3], quiz=quizzes[3], score=85, date_taken=datetime.utcnow()
            ),
        ]
        db.session.add_all(scores)

        db.session.commit()
        print("Sample data inserted successfully!")


if __name__ == "__main__":
    insert_data()
