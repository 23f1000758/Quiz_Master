from flask import Blueprint, render_template ,request,url_for ,redirect
from models.model import Subject, Chapter ,Quiz ,Score ,UserAnswer ,Question , Option
from controllers.database import db
from datetime import datetime
from sqlalchemy import func
from flask_login import current_user ,login_required
user_bp = Blueprint("user", __name__)

@user_bp.route("/user-subjects")
@login_required
def user_subjects():
    subjects = Subject.query.all()
    subject_data = []

    for subject in subjects:
        total_questions = sum(
            len(quiz.questions)
            for chapter in subject.chapters
            for quiz in chapter.quizzes
        )
        total_quizzes = sum(len(chapter.quizzes) for chapter in subject.chapters)
        total_chapters = len(subject.chapters)

        quizzes_attempted = (
            db.session.query(func.count(func.distinct(UserAnswer.quiz_id)))
            .join(Quiz, Quiz.id == UserAnswer.quiz_id)
            .join(Chapter, Chapter.id == Quiz.chapter_id)
            .filter(Chapter.subject_id == subject.id, UserAnswer.user_id == current_user.id)
            .scalar()
        )

        subject_data.append(
            {
                "id": subject.id,
                "name": subject.name,
                "num_chapters": total_chapters,
                "num_quizzes": total_quizzes,
                "total_questions": total_questions,
                "quizzes_attempted": quizzes_attempted or 0,
            }
        )

    return render_template("User/user_subjects.html", subject_data=subject_data)



@user_bp.route("/subjects/<int:subject_id>/chapters")
def subject_chapters(subject_id):
    subject = Subject.query.get_or_404(subject_id)
    chapters = subject.chapters  
    return render_template(
        "/User/subject_chapters.html", subject=subject, chapters=chapters
    )


@user_bp.route("/chapters/<int:chapter_id>/quizzes")
@login_required
def chapter_quizzes(chapter_id):
    chapter = Chapter.query.get_or_404(chapter_id)
    quizzes = chapter.quizzes

    attempted_quiz_ids = [score.quiz_id for score in current_user.scores]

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
    print(f"🚀 Submitting quiz with ID: {quiz_id} for user: {current_user.id}")

    # Fetch all questions for this quiz
    questions = Question.query.filter_by(quiz_id=quiz_id).all()
    print(f"📌 Total questions found: {len(questions)}")

    # Fetch all the user's answers for this quiz
    user_answers = UserAnswer.query.filter_by(
        user_id=current_user.id, quiz_id=quiz_id
    ).all()
    print(f"📌 Total user answers found: {len(user_answers)}")

    correct = 0

    # Create a dictionary for easy lookup {question_id: selected_option_id}
    user_answers_dict = {
        answer.question_id: answer.selected_option_id for answer in user_answers
    }

    for question in questions:
        selected_option_id = user_answers_dict.get(question.id)  # Get saved answer
        print(
            f"🔎 Question ID: {question.id}, Correct Option ID: {question.correct_option_id}, "
            f"User Selected: {selected_option_id}"
        )

        if selected_option_id == question.correct_option_id:
            print(f"✅ Correct answer for Question ID: {question.id}")
            correct += 1
        else:
            print(f"❌ Incorrect answer for Question ID: {question.id}")

    print(f"🏆 Total correct answers: {correct}")

    # Check if score entry already exists
    score_entry = Score.query.filter_by(
        user_id=current_user.id, quiz_id=quiz_id
    ).first()

    if score_entry:
        print(
            f"🔄 Updating existing score for user {current_user.id} in quiz {quiz_id} to {correct}"
        )
        score_entry.score = correct
        score_entry.date_taken = datetime.utcnow()
    else:
        print(
            f"🆕 Creating new score entry for user {current_user.id} in quiz {quiz_id}"
        )
        new_score = Score(
            user_id=current_user.id,
            quiz_id=quiz_id,
            score=correct,
            date_taken=datetime.utcnow(),
        )
        db.session.add(new_score)

    # Commit changes to database
    db.session.commit()
    print("✅ Score successfully saved to the database!")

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
