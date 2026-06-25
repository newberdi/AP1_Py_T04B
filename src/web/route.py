from flask import Blueprint, request, render_template, session, jsonify
from web.mapper import domain_to_web_game
from domain.model import GameBoard, GameStatus
from uuid import UUID


def create_game_blueprint(game_service, user_service):
    bp = Blueprint("game", __name__, template_folder="templates")

    def get_current_user():
        user_id = session.get("user_id")
        if user_id:
            return user_service.get_user(UUID(user_id))
        return None

    def unauthorized_response(message="Не авторизован"):
        """Стандартный ответ 401 по RFC 7617"""
        resp = jsonify({"error": message})
        resp.status_code = 401
        resp.headers["WWW-Authenticate"] = 'Basic realm="TicTacToe", charset="UTF-8"'
        return resp

    #  ГЛАВНАЯ
    @bp.route("/", methods=["GET"])
    def index():
        return render_template("game.html")

    # АВТОРИЗАЦИЯ
    @bp.route("/auth/json/signup", methods=["POST"])
    def json_signup():
        data = request.get_json()
        if not data:
            return jsonify({"error": "JSON обязателен"}), 400
        
        login = data.get("login", "").strip()
        password = data.get("password", "").strip()
        
        if not login or not password:
            return jsonify({"error": "Введите логин и пароль"}), 400
        
        # Валидация по RFC 7617
        from web.model import SignUpRequest, SignInRequest
        try:
            SignInRequest._validate_credentials(login, password)
        except ValueError as e:
            return jsonify({"error": str(e)}), 400
        
        signup_req = SignUpRequest(login=login, password=password)
        user = user_service.register(signup_req)
        if user is None:
            return jsonify({"error": "Пользователь с таким логином уже существует"}), 409
        
        session["user_id"] = str(user.id)
        return jsonify({"id": str(user.id), "login": user.login}), 201

    @bp.route("/auth/json/signin", methods=["POST"])
    def json_signin():
        auth_header = request.headers.get("Authorization", "")
        
        if not auth_header:
            return unauthorized_response("Заголовок Authorization обязателен")
        
        from web.model import SignInRequest
        try:
            signin_req = SignInRequest.from_header(auth_header)
        except ValueError as e:
            resp = jsonify({"error": str(e)})
            resp.status_code = 400
            return resp
        
        user_id = user_service.authenticate(signin_req.login, signin_req.password)
        if user_id is None:
            return unauthorized_response("Неверный логин или пароль")
        
        session["user_id"] = str(user_id)
        return jsonify({"id": str(user_id)}), 200

    # ПОЛЬЗОВАТЕЛЬ
    @bp.route("/user/json/<uuid:user_id>", methods=["GET"])
    def json_get_user(user_id):
        user = get_current_user()
        if not user:
            return unauthorized_response()
        requested_user = user_service.get_user(user_id)
        if requested_user is None:
            return jsonify({"error": "Пользователь не найден"}), 404
        return jsonify({"id": str(requested_user.id), "login": requested_user.login}), 200

    # ИГРЫ
    @bp.route("/game/json/create", methods=["POST"])
    def json_create_game():
        user = get_current_user()
        if not user:
            return unauthorized_response()
        data = request.get_json() or {}
        is_pvp = data.get("is_pvp", False)
        game = game_service.create_game(player_id=user.id, is_pvp=is_pvp)
        return jsonify(domain_to_web_game(game).to_dict()), 201

    @bp.route("/game/json/<uuid:game_id>", methods=["GET"])
    def json_get_game(game_id):
        user = get_current_user()
        if not user:
            return unauthorized_response()
        game = game_service.get_game(game_id)
        if game is None:
            return jsonify({"error": "Игра не найдена"}), 404
        return jsonify(domain_to_web_game(game).to_dict()), 200

    @bp.route("/game/json/<uuid:game_id>/join", methods=["POST"])
    def json_join_game(game_id):
        user = get_current_user()
        if not user:
            return unauthorized_response()
        try:
            game = game_service.join_game(game_id, user.id)
            return jsonify(domain_to_web_game(game).to_dict()), 200
        except ValueError as e:
            return jsonify({"error": str(e)}), 400

    @bp.route("/game/json/<uuid:game_id>/move", methods=["POST"])
    def json_make_move(game_id):
        user = get_current_user()
        if not user:
            return unauthorized_response()
        data = request.get_json()
        if not data:
            return jsonify({"error": "JSON обязателен"}), 400
        row = data.get("row")
        col = data.get("col")
        if row is None or col is None:
            return jsonify({"error": "Укажите row и col"}), 400
        game = game_service.get_game(game_id)
        if game is None:
            return jsonify({"error": "Игра не найдена"}), 404
        player_symbol = game.get_player_symbol(user.id)
        if player_symbol is None:
            if not game.is_pvp and game.player_x_id == user.id:
                player_symbol = 1
            else:
                return jsonify({"error": "Вы не участвуете в этой игре"}), 403
        old_grid = game.board.grid
        new_grid = list(list(r) for r in old_grid)
        new_grid[row][col] = player_symbol
        new_board = GameBoard(grid=tuple(tuple(r) for r in new_grid))
        try:
            updated_game = game_service.make_move(game_id, user.id, new_board)
            result = domain_to_web_game(updated_game).to_dict()
            if updated_game.status == GameStatus.PLAYER_X_WINS:
                result["winner"] = "player_x"
                result["winner_id"] = str(updated_game.player_x_id)
            elif updated_game.status == GameStatus.PLAYER_O_WINS:
                if updated_game.player_o_id:
                    result["winner"] = "player_o"
                    result["winner_id"] = str(updated_game.player_o_id)
                else:
                    result["winner"] = "computer"
            elif updated_game.status == GameStatus.DRAW:
                result["winner"] = "draw"
            return jsonify(result), 200
        except ValueError as e:
            return jsonify({"error": str(e)}), 400

    @bp.route("/games/json", methods=["GET"])
    def json_available_games():
        user = get_current_user()
        if not user:
            return unauthorized_response()
        games = game_service.get_available_games()
        result = []
        for g in games:
            if g.player_x_id != user.id:
                result.append(domain_to_web_game(g).to_dict())
        return jsonify(result), 200

    return bp