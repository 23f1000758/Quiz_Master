from flask import Blueprint, render_template, request
from models.model import Subject, Quiz

user_search_bp = Blueprint("user_search", __name__)


@user_search_bp.route("/user/search", methods=["GET", "POST"])
def user_search():
    query = request.args.get("q", "").strip()
    subjects = quizzes = []

    if query:
        subjects = Subject.query.filter(Subject.name.ilike(f"%{query}%")).all()
        quizzes = Quiz.query.filter(Quiz.name.ilike(f"%{query}%")).all()

    return render_template(
        "User/user_search.html",
        query=query,
        subjects=subjects,
        quizzes=quizzes,
    )
