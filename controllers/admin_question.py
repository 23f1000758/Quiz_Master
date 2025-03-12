from flask import Blueprint, render_template, request, redirect, url_for, flash
from models.model import Question, Option, Quiz
from controllers.database import db

question_bp = Blueprint("question", __name__)


@question_bp.route("/quiz/<int:quiz_id>/questions")
def question_list(quiz_id):
    questions = Question.query.filter_by(quiz_id=quiz_id).all()
    return render_template(
        "admin/question_list.html", questions=questions, quiz_id=quiz_id
    )


@question_bp.route("/quiz/<int:quiz_id>/questions/create", methods=["GET", "POST"])
def create_question(quiz_id):
    if request.method == "POST":
        question_text = request.form["question_text"]
        correct_option = int(request.form["correct_option"])

        question = Question(
            question_text=question_text, correct_option=correct_option, quiz_id=quiz_id
        )
        db.session.add(question)
        db.session.commit()

        options = request.form.getlist("option_text")
        for text in options:
            if text.strip():
                db.session.add(
                    Option(option_text=text.strip(), question_id=question.id)
                )
        db.session.commit()
        flash("Question added successfully!")
        return redirect(url_for("question.question_list", quiz_id=quiz_id))
    return render_template("admin/create_question.html", quiz_id=quiz_id)


@question_bp.route("/questions/edit/<int:id>", methods=["GET", "POST"])
def edit_question(id):
    question = Question.query.get_or_404(id)
    if request.method == "POST":
        question.question_text = request.form["question_text"]
        question.correct_option = int(request.form["correct_option"])
        db.session.commit()

        # Update options
        for option in question.options:
            db.session.delete(option)
        db.session.commit()

        new_options = request.form.getlist("option_text")
        for text in new_options:
            if text.strip():
                db.session.add(
                    Option(option_text=text.strip(), question_id=question.id)
                )
        db.session.commit()
        flash("Question updated!")
        return redirect(url_for("question.question_list", quiz_id=question.quiz_id))
    return render_template("admin/edit_question.html", question=question)


@question_bp.route("/questions/delete/<int:id>")
def delete_question(id):
    question = Question.query.get_or_404(id)
    quiz_id = question.quiz_id
    for option in question.options:
        db.session.delete(option)
    db.session.delete(question)
    db.session.commit()
    flash("Question deleted!")
    return redirect(url_for("question.question_list", quiz_id=quiz_id))
