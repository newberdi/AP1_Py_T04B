from uuid import UUID, uuid4
from datasource.database import db
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy import String, ForeignKey, Boolean
from sqlalchemy.orm import Mapped, mapped_column, relationship
import json


class GameBoardDB(db.Model):
    """SQLAlchemy-модель игрового поля"""
    __tablename__ = "game_boards"

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        default=uuid4
    )

    # [ [0,0,0], [0,1,0], [0,0,-1] ] → '[[0,0,0],[0,1,0],[0,0,-1]]'
    grid_json: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    # связь с игрой (одна доска — одна игра)
    game: Mapped["GameDB"] = relationship(
        "GameDB",
        back_populates="board",
        uselist=False # one-to-one
    )

    @property
    def grid(self):     # Десериализует
        return tuple(tuple(row) for row in json.loads(self.grid_json))

    @grid.setter
    def grid(self, value):  # Сериализует
        self.grid_json = json.dumps(value)

    def to_domain(self):
        from domain.model import GameBoard
        return GameBoard(grid=self.grid)

    @classmethod
    def from_domain(cls, domain_board):
        board_db = cls()
        board_db.grid = domain_board.grid
        return board_db


class GameDB(db.Model):
    """SQLAlchemy-модель игры"""
    __tablename__ = "games"

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True
    )

    board_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("game_boards.id"),
        nullable=False
    )

    # Связь с доской (жадная загрузка — всегда подгружаем доску вместе с игрой)
    board: Mapped[GameBoardDB] = relationship(
        "GameBoardDB",
        back_populates="game",
        lazy="joined",                  # joinedload — один JOIN вместо двух запросов
        cascade="all, delete-orphan",
        single_parent=True      # нельзя привязать к двум доскам
    )

    # Состояние игры (храним как строку — значение enum)
    status: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        default="waiting_for_players"
    )

    # UUID игрока X (может быть NULL, если игра против компьютера)
    player_x_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        nullable=True
    )

    # UUID игрока O (может быть NULL, если игра против компьютера)
    player_o_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        nullable=True
    )

    # True — PvP, False — против компьютера
    is_pvp: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False
    )

    def to_domain(self):
        from domain.model import Game, GameStatus
        return Game(
            id=self.id,
            board=self.board.to_domain(),
            status=GameStatus(self.status),
            player_x_id=self.player_x_id,
            player_o_id=self.player_o_id,
            is_pvp=self.is_pvp
        )

    @classmethod
    def from_domain(cls, domain_game):
        board_db = GameBoardDB.from_domain(domain_game.board)
        game_db = cls(
            id=domain_game.id,
            board=board_db,
            status=domain_game.status.value,
            player_x_id=domain_game.player_x_id,
            player_o_id=domain_game.player_o_id,
            is_pvp=domain_game.is_pvp
        )
        return game_db


class UserDB(db.Model):
    """SQLAlchemy-модель пользователя"""
    __tablename__ = "users"

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        default=uuid4
    )

    login: Mapped[str] = mapped_column(
        String(50),
        unique=True,
        nullable=False
    )

    password: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    def to_domain(self):
        from domain.model import User
        return User(
            id=self.id,
            login=self.login,
            password=self.password
        )

    @classmethod
    def from_domain(cls, domain_user):
        return cls(
            id=domain_user.id,
            login=domain_user.login,
            password=domain_user.password
        )