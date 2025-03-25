from flask import Blueprint, render_template, request, redirect, url_for, flash
from models.model import Quiz, Chapter
from controllers.database import db
from datetime import datetime

quiz_bp = Blueprint("quiz", __name__)


@quiz_bp.route("/quizzes/<int:chapter_id>")
def quiz_list(chapter_id):
    chapter = Chapter.query.get_or_404(chapter_id)
    quizzes = Quiz.query.filter_by(chapter_id=chapter_id).all()
    return render_template("admin/quiz_list.html", chapter=chapter, quizzes=quizzes)


@quiz_bp.route("/quizzes/create/<int:chapter_id>", methods=["GET", "POST"])
def create_quiz(chapter_id):
    chapter = Chapter.query.get_or_404(chapter_id)
    if request.method == "POST":
        name = request.form["name"]
        date_str = request.form.get("date")
        duration = request.form.get("duration")

        date = datetime.strptime(date_str, "%Y-%m-%d") if date_str else None

        quiz = Quiz(name=name, chapter_id=chapter_id, date=date, duration=duration)
        db.session.add(quiz)
        db.session.commit()
        flash("Quiz created successfully!")
        return redirect(url_for("quiz.quiz_list", chapter_id=chapter_id))
    # return render_template("admin/create_quiz.html", chapter=chapter)


@quiz_bp.route("/quizzes/edit/<int:id>", methods=["GET", "POST"])
def edit_quiz(id):
    quiz = Quiz.query.get_or_404(id)
    if request.method == "POST":
        quiz.name = request.form["name"]
        date_str = request.form.get("date")
        quiz.date = datetime.strptime(date_str, "%Y-%m-%d") if date_str else None
        quiz.duration = request.form.get("duration")
        db.session.commit()
        flash("Quiz updated successfully!")
        return redirect(url_for("quiz.quiz_list", chapter_id=quiz.chapter_id))
    # return render_template("admin/edit_quiz.html", quiz=quiz)


@quiz_bp.route("/quizzes/delete/<int:id>")
def delete_quiz(id):
    quiz = Quiz.query.get_or_404(id)
    chapter_id = quiz.chapter_id
    db.session.delete(quiz)
    db.session.commit()
    flash("Quiz deleted successfully!")
    return redirect(url_for("quiz.quiz_list", chapter_id=chapter_id))
