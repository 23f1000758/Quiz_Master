from flask import Flask
from flask_migrate import Migrate
from controllers.database import db
from controllers.auth import auth_bp
from models import model  


def create_app():
    app = Flask(__name__)
    app.secret_key = "super-secret"  
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///quiz.sqlite3"
    db.init_app(app)
    Migrate(app, db)

    app.register_blueprint(auth_bp)

    # Create Admin if not exists
    with app.app_context():
        model.create_admin_user()

    return app


app = create_app()

if __name__ == "__main__":
    app.run()
