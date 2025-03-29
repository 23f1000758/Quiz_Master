from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, login_required, logout_user, current_user
from controllers.database import db
from models.model import User, Quiz,  Question, Subject, Chapter ,UserAnswer
from sqlalchemy import func
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        full_name = request.form["full_name"]
        qualification = request.form.get("qualification")
        date_of_birth_str = request.form["dob"]
        date_of_birth = datetime.strptime(date_of_birth_str, "%Y-%m-%d").date()

        existing = User.query.filter_by(username=username).first()
        if existing:
            flash("User already exists!")
            return redirect(url_for("auth.register"))

        hashed_password = generate_password_hash(
            password, method="pbkdf2:sha256"
        )  # Hash password
        user = User(
            username=username,
            password=hashed_password,  # Store hashed password
            full_name=full_name,
            qualification=qualification,
            date_of_birth=date_of_birth,
            is_admin=False,
        )
        db.session.add(user)
        db.session.commit()
        flash("Registration successful!")
        return redirect(url_for("auth.login"))

    return render_template("register.html")


@auth_bp.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        user = User.query.filter_by(username=username).first()

        if user and check_password_hash(
            user.password, password
        ):  # Verify hashed password
            login_user(user)
            flash("Login successful!")
            if user.is_admin:
                return redirect(url_for("auth.admin_dashboard"))
            return redirect(url_for("auth.user_dashboard"))
        else:
            flash("Invalid credentials!")
            return redirect(url_for("auth.login"))
    return render_template("login.html")

@auth_bp.route("/admin-dashboard")
@login_required
def admin_dashboard():
    total_users = User.query.count()
    total_quizzes = Quiz.query.count()
    total_questions = Question.query.count()
    total_subjects = Subject.query.count()
    total_chapters = Chapter.query.count()
    if not current_user.is_admin:
        return redirect(url_for("auth.user_dashboard"))
    return render_template(
        "admin/admin_dashboard.html",
        total_users=total_users,
        total_quizzes=total_quizzes,
        total_questions=total_questions,
        total_subjects=total_subjects,
        total_chapters=total_chapters,
    )


# @auth_bp.route("/user-dashboard")
# @login_required
# def user_dashboard():
#     if current_user.is_admin:
#         return redirect(url_for("auth.admin_dashboard"))

    # subjects = Subject.query.all()
    # subject_data = []
    # for subject in subjects:
    #     total_questions = 0
    #     for chapter in subject.chapters:
    #         for quiz in chapter.quizzes:
    #             total_questions += len(quiz.questions)

    #     subject_data.append(
    #         {
    #             "id": subject.id,
    #             "name": subject.name,
    #             "num_chapters": len(subject.chapters),
    #             "total_questions": total_questions,
    #         }
    #     )
    # return render_template("User/user_dashboard.html",current_user =current_user)


@auth_bp.route("/user-dashboard")
@login_required
def user_dashboard():
    if current_user.is_admin:
        return redirect(url_for("auth.admin_dashboard"))

    
    total_subjects = Subject.query.count()
    total_chapters = Chapter.query.count()
    total_quizzes = Quiz.query.count()
    total_questions = Question.query.count()

    quizzes_attempted = (
        db.session.query(func.count(func.distinct(UserAnswer.quiz_id)))
        .filter(UserAnswer.user_id == current_user.id)
        .scalar()
    )

    correct_answers = (
        db.session.query(func.count(UserAnswer.id))
        .join(Question, UserAnswer.question_id == Question.id)
        .filter(UserAnswer.selected_option_id == Question.correct_option_id)
        .filter(UserAnswer.user_id == current_user.id)
        .scalar()
    )

    return render_template(
        "User/user_dashboard.html",
        current_user=current_user,
        total_subjects=total_subjects,
        total_chapters=total_chapters,
        total_quizzes=total_quizzes,
        total_questions=total_questions,
        quizzes_attempted=quizzes_attempted,
        correct_answers=correct_answers,
    )

@auth_bp.route("/logout")
@login_required
def logout():
    logout_user()
    flash("Logged out successfully.")
    return redirect(url_for("auth.login"))
