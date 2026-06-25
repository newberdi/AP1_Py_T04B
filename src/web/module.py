from web.route import create_game_blueprint


def register_blueprints(app, game_service, user_service):
    """Регистрирует все blueprint'ы в приложении"""
    bp = create_game_blueprint(game_service, user_service)
    app.register_blueprint(bp)