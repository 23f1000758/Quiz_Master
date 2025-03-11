from flask import Flask
from flask_migrate import Migrate
from controllers.database import db


def create_app():
    app = Flask(__name__, instance_relative_config=True)
    app.debug = True
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///quiz.sqlite3"
    db.init_app(app)
    Migrate(app, db)

    # Import models after db init
    from models import model

    return app


app = create_app()

if __name__ == "__main__":
    app.run()
