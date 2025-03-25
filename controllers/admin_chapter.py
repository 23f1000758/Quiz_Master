from flask import Blueprint, render_template, request, redirect, url_for, flash
from models.model import Chapter, Subject
from controllers.database import db

chapter_bp = Blueprint("chapter", __name__)


@chapter_bp.route("/chapters/<int:subject_id>")
def chapter_list(subject_id):
    chapters = Chapter.query.filter_by(subject_id=subject_id).all()
    subject = Subject.query.get_or_404(subject_id)
    return render_template(
        "admin/chapter_list.html", chapters=chapters, subject=subject
    )

@chapter_bp.route("/chapters/create/<int:subject_id>", methods=["GET", "POST"])
def create_chapter(subject_id):
    if request.method == "POST":
        name = request.form["name"]
        description = request.form.get("description")
        chapter = Chapter(name=name, description=description, subject_id=subject_id)
        db.session.add(chapter)
        db.session.commit()
        flash("Chapter created successfully!")
        return redirect(url_for("chapter.chapter_list", subject_id=subject_id))

    # return render_template(
    #     "admin/create_chapter.html", subject_id=subject_id
    # )  # Only passing ID

@chapter_bp.route("/chapters/edit/<int:id>", methods=["GET", "POST"])
def edit_chapter(id):
    chapter = Chapter.query.get_or_404(id)
    if request.method == "POST":
        chapter.name = request.form["name"]  # Changed from title to name
        chapter.description = request.form.get("description")
        db.session.commit()
        flash("Chapter updated successfully!")
        return redirect(
            url_for("chapter.chapter_list", subject_id=chapter.subject_id)
        )  # Redirect to correct subject

    # subjects = Subject.query.all()
    # return render_template(
    #     "admin/edit_chapter.html", chapter=chapter, subjects=subjects
    # )


@chapter_bp.route("/chapters/delete/<int:id>")
def delete_chapter(id):
    chapter = Chapter.query.get_or_404(id)
    subject_id = chapter.subject_id  # Store subject_id before deleting

    db.session.delete(chapter)
    db.session.commit()
    flash("Chapter deleted successfully!")

    return redirect(
        url_for("chapter.chapter_list", subject_id=subject_id)
    )  
