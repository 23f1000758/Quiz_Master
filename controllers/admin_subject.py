from flask import Blueprint, render_template, request, redirect, url_for, flash
from models.model import Subject
from controllers.database import db

subject_bp = Blueprint("subject", __name__)


@subject_bp.route("/subjects")
def subject_list():
    subjects = Subject.query.all()
    return render_template("admin/subject_list.html", subjects=subjects)


@subject_bp.route("/subjects/create", methods=["GET", "POST"])
def create_subject():
    if request.method == "POST":
        name = request.form["name"]
        description = request.form.get("description")

        if Subject.query.filter_by(name=name).first():
            flash("Subject already exists!")
            return redirect(url_for("subject.create_subject"))

        subject = Subject(name=name, description=description)
        db.session.add(subject)
        db.session.commit()
        flash("Subject created successfully!")
        return redirect(url_for("subject.subject_list"))
    # return render_template("admin/create_subject.html")


@subject_bp.route("/subjects/edit/<int:id>", methods=["GET", "POST"])
def edit_subject(id):
    subject = Subject.query.get_or_404(id)
    if request.method == "POST":
        subject.name = request.form["name"]
        subject.description = request.form.get("description")
        db.session.commit()
        flash("Subject updated!")
        return redirect(url_for("subject.subject_list"))
    
    # return render_template("admin/edit_subject.html", subject=subject)


@subject_bp.route("/subjects/delete/<int:id>")
def delete_subject(id):
    subject = Subject.query.get_or_404(id)
    db.session.delete(subject)
    db.session.commit()
    flash("Subject deleted!")
    return redirect(url_for("subject.subject_list"))
