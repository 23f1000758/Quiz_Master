from flask import Blueprint, render_template
from models.model import User, Quiz, Score, Subject, Chapter, UserAnswer, Question

user_stats_bp = Blueprint("user_stats", __name__)


@user_stats_bp.route("/user/performance/<int:user_id>")
def user_performance(user_id):
    # ✅ Quiz Scores
    quiz_scores = Score.query.filter_by(user_id=user_id).all()
    quiz_chart_data = []

    for score in quiz_scores:
        correct = (
            UserAnswer.query.filter_by(user_id=user_id, question_id=Question.id)
            .filter(Question.correct_option_id == UserAnswer.selected_option_id)
            .filter(Question.quiz_id == score.quiz_id)
            .count()
        )

        wrong = (
            UserAnswer.query.filter_by(user_id=user_id, question_id=Question.id)
            .filter(Question.correct_option_id != UserAnswer.selected_option_id)
            .filter(Question.quiz_id == score.quiz_id)
            .count()
        )

        quiz_chart_data.append(
            {
                "quiz": score.quiz.name,
                "score": score.score,
                "date": score.quiz.date.strftime("%Y-%m-%d"),
                "correct": correct,
                "wrong": wrong,
            }
        )

    # ✅ Performance Trend Over Time
    performance_trend = sorted(
        [
            {"date": score.quiz.date.strftime("%Y-%m-%d"), "score": score.score}
            for score in quiz_scores
        ],
        key=lambda x: x["date"],
    )

    # ✅ Average Score Per Subject + Attempts
    subjects = Subject.query.all()
    subject_score_data = []
    attempts_per_subject = []

    for subject in subjects:
        subject_quiz_ids = [
            quiz.id for chapter in subject.chapters for quiz in chapter.quizzes
        ]

        subject_scores = Score.query.filter(
            Score.user_id == user_id, Score.quiz_id.in_(subject_quiz_ids)
        ).all()

        total_score = sum(s.score for s in subject_scores)
        count = len(subject_scores)
        avg_score = round(total_score / count, 2) if count > 0 else 0

        subject_score_data.append({"subject": subject.name, "score": avg_score})
        attempts_per_subject.append({"subject": subject.name, "count": count})

    # ✅ Correct vs Wrong Answers (Total)
    total_correct = sum(q["correct"] for q in quiz_chart_data)
    total_wrong = sum(q["wrong"] for q in quiz_chart_data)

    # ✅ Top 5 High/Low Scoring Quizzes
    top_quizzes = sorted(quiz_chart_data, key=lambda x: x["score"], reverse=True)[:5]
    bottom_quizzes = sorted(quiz_chart_data, key=lambda x: x["score"])[:5]

    # ✅ User vs Global Average Score
    user_avg = (
        round(sum(s["score"] for s in quiz_chart_data) / len(quiz_chart_data), 2)
        if quiz_chart_data
        else 0
    )
    all_scores = Score.query.all()
    global_avg = (
        round(sum(s.score for s in all_scores) / len(all_scores), 2)
        if all_scores
        else 0
    )

    return render_template(
        "User/performance_chart.html",
        quiz_chart_data=quiz_chart_data,
        subject_chart_data=subject_score_data,
        performance_trend=performance_trend,
        total_correct=total_correct,
        total_wrong=total_wrong,
        attempts_per_subject=attempts_per_subject,
        top_quizzes=top_quizzes,
        bottom_quizzes=bottom_quizzes,
        user_avg=user_avg,
        global_avg=global_avg,
        user_id=user_id,
    )
