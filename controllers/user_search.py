from flask import Blueprint, render_template, request
from models.model import Subject, Quiz
from flask_login import current_user, login_required

user_search_bp = Blueprint("user_search", __name__)


@user_search_bp.route("/user/search", methods=["GET", "POST"])
@login_required  # Ensures only logged-in users can search
def user_search():
    query = request.args.get("q", "").strip()
    subjects = quizzes = []

    if query:
        subjects = Subject.query.filter(Subject.name.ilike(f"%{query}%")).all()
        quizzes = Quiz.query.filter(Quiz.name.ilike(f"%{query}%")).all()

    attempted_quiz_ids = {score.quiz_id for score in current_user.scores}

    quiz_question_counts = {quiz.id: len(quiz.questions) for quiz in quizzes}

    return render_template(
        "User/user_search.html",
        query=query,
        subjects=subjects,
        quizzes=quizzes,
        attempted_quiz_ids=attempted_quiz_ids,  
        quiz_question_counts=quiz_question_counts, 
    )
