from flask import Blueprint, render_template ,request,url_for ,redirect
from models.model import Subject, Chapter ,Quiz ,Score ,UserAnswer ,Question , Option
from controllers.database import db
from datetime import datetime
from flask_login import current_user ,login_required
user_bp = Blueprint("user", __name__)


@user_bp.route("/subjects/<int:subject_id>/chapters")
def subject_chapters(subject_id):
    subject = Subject.query.get_or_404(subject_id)
    chapters = subject.chapters  # FIXED LINE
    return render_template(
        "/User/subject_chapters.html", subject=subject, chapters=chapters
    )


@user_bp.route("/chapters/<int:chapter_id>/quizzes")
@login_required
def chapter_quizzes(chapter_id):
    chapter = Chapter.query.get_or_404(chapter_id)
    quizzes = chapter.quizzes

    # Get quiz IDs attempted by user
    attempted_quiz_ids = [score.quiz_id for score in current_user.scores]

    # Compute total questions per quiz
    quiz_question_counts = {quiz.id: len(quiz.questions) for quiz in quizzes}

    return render_template(
        "User/chapter_quizzes.html",
        chapter=chapter,
        quizzes=quizzes,
        attempted_quiz_ids=attempted_quiz_ids,
        quiz_question_counts=quiz_question_counts,
    )

@user_bp.route("/quiz/<int:quiz_id>/attempt/<int:q_index>", methods=["GET", "POST"])
@login_required
def attempt_quiz(quiz_id, q_index):
    quiz = Quiz.query.get_or_404(quiz_id)
    questions = Question.query.filter_by(quiz_id=quiz.id).all()
    total_questions = len(questions)

    # Handle edge case: invalid index
    if q_index >= total_questions:
        return redirect(url_for("user.quiz_complete", quiz_id=quiz.id))

    question = questions[q_index]
    options = Option.query.filter_by(question_id=question.id).all()

    if request.method == "POST":
        selected_option_id = request.form.get(f"question_{question.id}")
        if selected_option_id:
            selected_option_id = int(selected_option_id)

            # Save or update user answer
            existing_answer = UserAnswer.query.filter_by(
                user_id=current_user.id, quiz_id=quiz.id, question_id=question.id
            ).first()

            if existing_answer:
                existing_answer.selected_option_id = selected_option_id
            else:
                user_answer = UserAnswer(
                    user_id=current_user.id,
                    quiz_id=quiz.id,
                    question_id=question.id,
                    selected_option_id=selected_option_id,
                )
                db.session.add(user_answer)
            db.session.commit()

        # AFTER SAVING ANSWER, check if this was the LAST question
        if q_index + 1 >= total_questions:
            return redirect(url_for("user.quiz_complete", quiz_id=quiz.id))
        else:
            return redirect(
                url_for("user.attempt_quiz", quiz_id=quiz.id, q_index=q_index + 1)
            )

    # Pre-fill previously selected answer (for GET)
    existing_answer = UserAnswer.query.filter_by(
        user_id=current_user.id, quiz_id=quiz.id, question_id=question.id
    ).first()

    user_answer_id = existing_answer.selected_option_id if existing_answer else None

    return render_template(
        "User/attempt_quiz.html",
        quiz=quiz,
        question=question,
        options=options,
        current_index=q_index,
        total_questions=total_questions,
        user_answer_id=user_answer_id,
    )


@user_bp.route("/quiz/<int:quiz_id>/submit", methods=["POST"])
@login_required
def quiz_submit(quiz_id):
    # quiz = Quiz.query.get_or_404(quiz_id)
    questions = Question.query.filter_by(quiz_id=quiz_id).all()
    correct = 0

    for question in questions:
        selected_option_id = request.form.get(f"question_{question.id}")

        if selected_option_id:
            selected_option_id = int(selected_option_id)
            # selected_option = Option.query.get(selected_option_id)

            # Check if answer already exists to prevent duplicates (optional safety)
            existing_answer = UserAnswer.query.filter_by(
                user_id=current_user.id, quiz_id=quiz_id, question_id=question.id
            ).first()

            if not existing_answer:
                user_answer = UserAnswer(
                    user_id=current_user.id,
                    quiz_id=quiz_id,
                    question_id=question.id,
                    selected_option_id=selected_option_id,
                )
                db.session.add(user_answer)

            # Compare selected with correct answer
            if selected_option_id == question.correct_option_id:
                correct += 1

    # Save total score
    existing_score = Score.query.filter_by(
        user_id=current_user.id, quiz_id=quiz_id
    ).first()
    if existing_score:
        existing_score.score = correct
        existing_score.date_taken = datetime.utcnow()
    else:
        new_score = Score(
            user_id=current_user.id,
            quiz_id=quiz_id,
            score=correct,
            date_taken=datetime.utcnow(),
        )
        db.session.add(new_score)

    db.session.commit()

    return redirect(url_for("user.quiz_result", quiz_id=quiz_id))


@user_bp.route("/quiz/<int:quiz_id>/result")
@login_required
def quiz_result(quiz_id):
    quiz = Quiz.query.get_or_404(quiz_id)
    questions = Question.query.filter_by(quiz_id=quiz.id).all()

    user_answers = {}
    correct_answers = {}
    correct = 0

    for question in questions:
        # Fetch correct option using correct_option_id
        correct_option = Option.query.get(question.correct_option_id)
        correct_answers[question.id] = correct_option

        # Fetch user's selected option
        user_answer = UserAnswer.query.filter_by(
            user_id=current_user.id, quiz_id=quiz.id, question_id=question.id
        ).first()

        if user_answer:
            selected_option = Option.query.get(user_answer.selected_option_id)
            user_answers[question.id] = selected_option
            if selected_option and selected_option.id == question.correct_option_id:
                correct += 1
        else:
            user_answers[question.id] = None

    return render_template(
        "User/quiz_result.html",
        quiz=quiz,
        questions=questions,
        user_answers=user_answers,
        correct_answers=correct_answers,
        score=correct,
        total=len(questions),
    )


@user_bp.route("/quiz/<int:quiz_id>/complete")
@login_required
def quiz_complete(quiz_id):
    quiz = Quiz.query.get_or_404(quiz_id)
    questions = Question.query.filter_by(quiz_id=quiz.id).all()
    return render_template(
        "User/quiz_complete.html", quiz=quiz, total_questions=len(questions)
    )
