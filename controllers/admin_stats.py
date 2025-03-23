from flask import Blueprint, render_template
from models.model import User, Quiz, Score, Question, Subject, Chapter
from sqlalchemy import func

admin_stats_bp = Blueprint("admin_stats", __name__)


@admin_stats_bp.route("/admin/stats")
def admin_stats():
    total_users = User.query.count()
    total_quizzes = Quiz.query.count()
    total_questions = Question.query.count()
    total_subjects = Subject.query.count()
    total_chapters = Chapter.query.count()

    # Global average score
    all_scores = Score.query.all()
    if all_scores:
        global_avg_score = round(sum(s.score for s in all_scores) / len(all_scores), 2)
    else:
        global_avg_score = 0

    
    most_attempted = (
        Score.query.with_entities(Score.quiz_id, func.count(Score.id).label("count"))
        .group_by(Score.quiz_id)
        .order_by(func.count(Score.id).desc())
        .first()
    )
    most_attempted_quiz = None
    most_attempted_count = 0
    if most_attempted:
        quiz = Quiz.query.get(most_attempted.quiz_id)
        most_attempted_quiz = quiz.name
        most_attempted_count = most_attempted.count

    # Highest average scoring quiz
    quizzes = Quiz.query.all()
    highest_avg_quiz = None
    highest_avg_score = 0
    for quiz in quizzes:
        quiz_scores = [s.score for s in quiz.scores]
        if quiz_scores:
            avg_score = round(sum(quiz_scores) / len(quiz_scores), 2)
            if avg_score > highest_avg_score:
                highest_avg_score = avg_score
                highest_avg_quiz = quiz.name

    # Participation trend
    participation_data = (
        Score.query.with_entities(func.date(Score.date_taken), func.count(Score.id))
        .group_by(func.date(Score.date_taken))
        .order_by(func.date(Score.date_taken))
        .all()
    )
    participation_dates = [p[0] for p in participation_data]
    participation_counts = [p[1] for p in participation_data]

    return render_template(
        "Admin/admin_stats.html",
        total_users=total_users,
        total_quizzes=total_quizzes,
        total_questions=total_questions,
        total_subjects=total_subjects,
        total_chapters=total_chapters,
        global_avg_score=global_avg_score,
        most_attempted_quiz=most_attempted_quiz,
        most_attempted_count=most_attempted_count,
        highest_avg_quiz=highest_avg_quiz,
        highest_avg_score=highest_avg_score,
        participation_dates=participation_dates,
        participation_counts=participation_counts,
    )
