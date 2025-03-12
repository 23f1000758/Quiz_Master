from flask import Blueprint, render_template
from flask_login import login_required, current_user
from models.model import User  # adjust path accordingly
from functools import wraps

admin_view_bp = Blueprint("admin_view", __name__, url_prefix="/admin")


def admin_required(func):
    @wraps(func)
    def decorated_view(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            return "Access Denied", 403
        return func(*args, **kwargs)

    return decorated_view


@admin_view_bp.route("/users")
# @login_required
# @admin_required
def view_all_users():
    users = User.query.all()
    return render_template("admin/view_user.html", users=users)
