from flask import Flask
import os
from config import Config
from di.container import Container
from datasource.database import db


def main():
    # Путь к папке web
    web_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "web")
    template_dir = os.path.join(web_dir, "templates")
    static_dir = os.path.join(web_dir, "static")
    
    app = Flask(__name__, template_folder=template_dir, static_folder=static_dir)
    app.static_url_path = "/static"
    app.config.from_object(Config)
    app.secret_key = os.getenv("SECRET_KEY", "super-secret-key")

    container = Container(app)
    game_service = container.get_game_service()
    user_service = container.get_user_service()

    # импорт здесь, чтобы избежать циклических импортов
    # (модуль web может ссылаться на что-то, что ещё не создано)
    from web.module import register_blueprints
    register_blueprints(app, game_service, user_service)

    with app.app_context():
        db.create_all()

    app.run(host="localhost", port=5000, debug=False)


if __name__ == "__main__":
    main()