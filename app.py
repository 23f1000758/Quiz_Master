from flask import Flask
from flask_migrate import Migrate
from controllers.database import db
from controllers.auth import auth_bp
from models import model  
from controllers.admin_subject import subject_bp
from controllers.admin_chapter import chapter_bp
from controllers.admin_quiz import quiz_bp
from controllers.admin_question import question_bp
from controllers.admin_view import admin_view_bp
from flask_login import LoginManager


login_manager = LoginManager()
def create_app():
    app = Flask(__name__)
    app.secret_key = "super-secret"  
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///quiz.sqlite3"
    db.init_app(app)
    Migrate(app, db)
    login_manager.init_app(app)
    login_manager.login_view = "auth.login"
    @login_manager.user_loader
    def load_user(user_id):
        return model.User.query.get(int(user_id))
    
    app.register_blueprint(auth_bp)
    app.register_blueprint(subject_bp)
    app.register_blueprint(chapter_bp)
    app.register_blueprint(quiz_bp)
    app.register_blueprint(question_bp)
    app.register_blueprint(admin_view_bp)

    # Create Admin if not exists
    with app.app_context():
        model.create_admin_user()

    return app


app = create_app()

if __name__ == "__main__":
    app.run()
