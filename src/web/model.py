from uuid import UUID


class GameBoardWeb:
    """Модель игрового поля в JSON-представлении"""

    def __init__(self, grid):
        if len(grid) != 3:
            raise ValueError("Игровое поле должно быть матрицей 3x3")
        for row in grid:
            if len(row) != 3:
                raise ValueError("Игровое поле должно быть матрицей 3x3")
        self._grid = grid

    @property
    def grid(self):
        return self._grid

    def to_dict(self):
        return {"grid": self._grid}

    @classmethod
    def from_dict(cls, data):
        grid = data.get("grid")
        if grid is None:
            raise ValueError("Поле 'grid' обязательно")
        grid = tuple(tuple(row) for row in grid)
        return cls(grid=grid)

    def __repr__(self):
        return "GameBoardWeb(grid={})".format(self._grid)


class GameWeb:
    """Модель текущей игры для веб-слоя"""

    def __init__(self, id, board, status=None, player_x_id=None,
                 player_o_id=None, is_pvp=False):
        self._id = id
        self._board = board
        self._status = status
        self._player_x_id = player_x_id
        self._player_o_id = player_o_id
        self._is_pvp = is_pvp

    @property
    def id(self):
        return self._id

    @property
    def board(self):
        return self._board

    @property
    def status(self):
        return self._status

    @property
    def player_x_id(self):
        return self._player_x_id

    @property
    def player_o_id(self):
        return self._player_o_id

    @property
    def is_pvp(self):
        return self._is_pvp

    def to_dict(self):
        result = {
            "id": str(self._id),
            "board": self._board.to_dict(),
            "status": self._status,
            "is_pvp": self._is_pvp
        }
        if self._player_x_id:
            result["player_x_id"] = str(self._player_x_id)
        if self._player_o_id:
            result["player_o_id"] = str(self._player_o_id)
        return result

    @classmethod
    def from_dict(cls, data):
        id_str = data.get("id")
        if id_str is None:
            raise ValueError("Поле 'id' обязательно")
        board_data = data.get("board")
        if board_data is None:
            raise ValueError("Поле 'board' обязательно")
        return cls(
            id=UUID(id_str),
            board=GameBoardWeb.from_dict(board_data),
            status=data.get("status"),
            player_x_id=UUID(data["player_x_id"]) if data.get("player_x_id") else None,
            player_o_id=UUID(data["player_o_id"]) if data.get("player_o_id") else None,
            is_pvp=data.get("is_pvp", False)
        )

    def __repr__(self):
        return "GameWeb(id={}, status={})".format(self._id, self._status)


class SignUpRequest:
    """Модель запроса на регистрацию"""

    def __init__(self, login, password):
        self._login = login
        self._password = password

    @property
    def login(self):
        return self._login

    @property
    def password(self):
        return self._password

    @classmethod
    def from_dict(cls, data):
        login = data.get("login")
        password = data.get("password")
        if not login:
            raise ValueError("Поле 'login' обязательно")
        if not password:
            raise ValueError("Поле 'password' обязательно")
        return cls(login=login, password=password)


class SignInRequest:
    """
    Модель запроса на авторизацию (RFC 7617 проверка)
    """

    def __init__(self, login, password):
        self._login = login
        self._password = password

    @property
    def login(self):
        return self._login

    @property
    def password(self):
        return self._password

    @staticmethod
    def _validate_credentials(login, password):
        """
        Проверка логина и пароля по RFC 7617:
        - Не должны содержать управляющие символы (коды 0x00-0x1F, 0x7F)
        - Не должны содержать не-ASCII символы (только UTF-8 разрешён,
          но user-id и password в Basic — это фактически ASCII)
        - Логин не должен содержать ':'
        """
        # Проверка на управляющие символы (0x00-0x1F и 0x7F)
        def has_control_chars(s):
            for ch in s:
                code = ord(ch)
                if code <= 0x1F or code == 0x7F:
                    return True
            return False

        if has_control_chars(login):
            raise ValueError("Логин не должен содержать управляющие символы")
        if has_control_chars(password):
            raise ValueError("Пароль не должен содержать управляющие символы")

        # Логин не должен содержать двоеточие (RFC 7617)
        if ":" in login:
            raise ValueError("Логин не должен содержать символ ':'")

    @classmethod
    def from_base64(cls, base64_string):
        """
        Декодирует base64(login:password) в SignInRequest.
        RFC 7617: сервер ожидает кодировку UTF-8 при формировании строки
        """
        import base64
        try:
            # Декодируем base64 в байты
            decoded_bytes = base64.b64decode(base64_string)
            # Преобразуем байты в строку UTF-8
            decoded = decoded_bytes.decode("utf-8")
        except (ValueError, UnicodeDecodeError):
            raise ValueError("Неверный формат заголовка Authorization")

        # Разделяем логин и пароль по первому двоеточию
        if ":" not in decoded:
            raise ValueError("Неверный формат: отсутствует разделитель ':'")

        login, password = decoded.split(":", 1)

        # Валидируем по RFC 7617
        cls._validate_credentials(login, password)

        return cls(login=login, password=password)

    @classmethod
    def from_header(cls, header_value):
        """
        Извлекает логин и пароль из заголовка Authorization: Basic <base64>
        """
        if not header_value:
            raise ValueError("Заголовок Authorization отсутствует")

        parts = header_value.split(" ", 1)
        if len(parts) != 2 or parts[0].lower() != "basic":
            raise ValueError("Заголовок Authorization должен быть Basic")

        return cls.from_base64(parts[1])