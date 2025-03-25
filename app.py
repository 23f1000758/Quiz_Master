from flask import Flask
from flask_migrate import Migrate
from flask_login import LoginManager
from controllers.database import db
from controllers.auth import auth_bp
from models import model
from controllers.admin_subject import subject_bp
from controllers.admin_chapter import chapter_bp
from controllers.admin_quiz import quiz_bp
from controllers.admin_question import question_bp
from controllers.admin_view import admin_view_bp
from controllers.user_chapter import user_bp
from controllers.admin_search import search_bp
from controllers.user_search import user_search_bp
from controllers.API import api_bp
from controllers.user_stats import user_stats_bp
from controllers.admin_stats import admin_stats_bp

login_manager = LoginManager()


def create_app():
    app = Flask(__name__)
    
    app.secret_key = "super-secret"  # Change this in production

    # Database config
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///quiz.sqlite3"
    db.init_app(app)
    Migrate(app, db)

    # Flask-Login setup
    login_manager.init_app(app)
    login_manager.login_view = "auth.login"

    @login_manager.user_loader
    def load_user(user_id):
        return model.User.query.get(int(user_id))

    # Register blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(subject_bp)
    app.register_blueprint(chapter_bp)
    app.register_blueprint(quiz_bp)
    app.register_blueprint(question_bp)
    app.register_blueprint(admin_view_bp)
    app.register_blueprint(user_bp, url_prefix="/user")
    app.register_blueprint(search_bp)
   
    app.register_blueprint(user_search_bp)
    app.register_blueprint(api_bp)
    app.register_blueprint(user_stats_bp)
    app.register_blueprint(admin_stats_bp)


    with app.app_context():
        model.create_admin_user()

    return app


app = create_app()

if __name__ == "__main__":
    app.config["TEMPLATES_AUTO_RELOAD"] = True
    app.config["SEND_FILE_MAX_AGE_DEFAULT"] = 0
    app.run(debug=True)
