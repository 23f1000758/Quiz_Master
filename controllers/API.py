from flask import Blueprint, jsonify,render_template
from models.model import Subject, Chapter, Quiz, Score


api_bp = Blueprint("api", __name__)
@api_bp.route("/api_test")
def api_test():
    return render_template("/admin/api_test.html")

@api_bp.route("/api/subjects", methods=["GET"])
def get_subjects():
    subjects = Subject.query.all()
    return jsonify([{"id": s.id, "name": s.name} for s in subjects])


@api_bp.route("/api/chapters", methods=["GET"])
def get_chapters():
    chapters = Chapter.query.all()
    return jsonify(
        [{"id": c.id, "name": c.name, "subject_id": c.subject_id} for c in chapters]
    )


@api_bp.route("/api/chapters/<int:subject_id>", methods=["GET"])
def get_chapters_by_subject(subject_id):
    chapters = Chapter.query.filter_by(subject_id=subject_id).all()
    return jsonify(
        [{"id": c.id, "name": c.name, "subject_id": c.subject_id} for c in chapters]
    )


@api_bp.route("/api/quizzes", methods=["GET"])
def get_quizzes():
    quizzes = Quiz.query.all()
    return jsonify(
        [{"id": q.id, "name": q.name, "chapter_id": q.chapter_id} for q in quizzes]
    )


@api_bp.route("/api/quizzes/<int:chapter_id>", methods=["GET"])
def get_quizzes_by_chapter(chapter_id):
    quizzes = Quiz.query.filter_by(chapter_id=chapter_id).all()
    return jsonify(
        [{"id": q.id, "name": q.name, "chapter_id": q.chapter_id} for q in quizzes]
    )


@api_bp.route("/api/scores", methods=["GET"])
def get_scores():
    scores = Score.query.all()
    return jsonify(
        [
            {"id": s.id, "user_id": s.user_id, "quiz_id": s.quiz_id, "score": s.score}
            for s in scores
        ]
    )


@api_bp.route("/api/scores/user/<int:user_id>", methods=["GET"])
def get_scores_by_user(user_id):
    scores = Score.query.filter_by(user_id=user_id).all()
    return jsonify(
        [
            {"id": s.id, "user_id": s.user_id, "quiz_id": s.quiz_id, "score": s.score}
            for s in scores
        ]
    )
