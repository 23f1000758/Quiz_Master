from flask import Blueprint , render_template ,request ,redirect,url_for
from models.model import User ,Subject ,Question,Quiz
from controllers.database import db

search_bp= Blueprint("search" , __name__)


@search_bp.route("/search", methods=["GET", "POST"])
def admin_search():
    query = request.args.get("q", "").strip()
    users = subjects = quizzes = questions = []

    if query:
        users = User.query.filter(User.username.ilike(f"%{query}%")).all()
        subjects = Subject.query.filter(Subject.name.ilike(f"%{query}%")).all()
        quizzes = Quiz.query.filter(Quiz.name.ilike(f"%{query}%")).all()
        questions = Question.query.filter(
            Question.question_text.ilike(f"%{query}%")
        ).all()

    return render_template(
        "admin/admin_search.html",
        query=query,
        users=users,
        subjects=subjects,
        quizzes=quizzes,
        questions=questions,
    )
