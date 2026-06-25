from uuid import UUID
from enum import Enum


class GameBoard:
    """Модель игрового поля — матрица 3x3"""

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

    def __eq__(self, other):
        if not isinstance(other, GameBoard):
            return False
        return self._grid == other._grid

    def __hash__(self):
        return hash(self._grid)

    def __repr__(self):
        return "GameBoard(grid={})".format(self._grid)


class GameStatus(Enum):

    WAITING_FOR_PLAYERS = "waiting_for_players"  
    PLAYER_X_TURN = "player_x_turn"
    PLAYER_O_TURN = "player_o_turn"
    PLAYER_X_WINS = "player_x_wins"
    PLAYER_O_WINS = "player_o_wins"
    DRAW = "draw"


class Game:
    """
    Текущая игра с уникальным идентификатором
    """

    def __init__(self, id, board, status=GameStatus.WAITING_FOR_PLAYERS,
                 player_x_id=None, player_o_id=None, is_pvp=False):
        if not isinstance(id, UUID):
            raise TypeError("id должен быть UUID")
        
        self._id = id
        self._board = board
        self._status = status
        self._player_x_id = player_x_id      # UUID игрока, играющего за X (1)
        self._player_o_id = player_o_id      # UUID игрока, играющего за O (-1)
        self._is_pvp = is_pvp                # True — игра против игрока, False — против компьютера

    @property
    def id(self):
        return self._id

    @property
    def board(self):
        return self._board

    @property
    def status(self):
        return self._status

    @status.setter
    def status(self, value):
        self._status = value

    @property
    def player_x_id(self):
        return self._player_x_id

    @player_x_id.setter
    def player_x_id(self, value):
        self._player_x_id = value

    @property
    def player_o_id(self):
        return self._player_o_id

    @player_o_id.setter
    def player_o_id(self, value):
        self._player_o_id = value

    @property
    def is_pvp(self):
        return self._is_pvp

    @is_pvp.setter
    def is_pvp(self, value):
        self._is_pvp = value

    def get_player_symbol(self, player_id):
        """
        Возвращает символ игрока (1 для X, -1 для O) или None
        """
        if player_id == self._player_x_id:
            return 1
        elif player_id == self._player_o_id:
            return -1
        return None

    def get_current_player_id(self):
        """
        Возвращает UUID игрока, который сейчас должен ходить
        """
        if self._status == GameStatus.PLAYER_X_TURN:
            return self._player_x_id
        elif self._status == GameStatus.PLAYER_O_TURN:
            return self._player_o_id
        return None

    def __eq__(self, other):
        if not isinstance(other, Game):
            return False
        return self._id == other._id

    def __hash__(self):
        return hash(self._id)

    def __repr__(self):
        return "Game(id={}, status={}, is_pvp={})".format(
            self._id, self._status, self._is_pvp
        )


class User:
    # Содержит UUID, логин и пароль

    def __init__(self, id: UUID, login: str, password: str):
        if not isinstance(id, UUID):
            raise TypeError("id должен быть UUID")
        self._id = id
        self._login = login
        self._password = password
    
    @property
    def id(self) -> UUID:
        return self._id
    
    @property
    def login(self) -> str:
        return self._login
    
    @property
    def password(self) -> str:
        return self._password
    
    def __eq__(self, other):
        if not isinstance(other, User):
            return False
        return self._id == other._id
    
    def __hash__(self):
        return hash(self._id)
    
    def __repr__(self):
        return f"User(id={self._id}, login={self._login})"