from datasource.repository import GameRepository
from datasource.user_repository import UserRepository
from domain.service import GameServiceImplement
from domain.user_service import UserServiceImplement
from datasource.database import db


class Container:
    def __init__(self, app=None):
        self._game_repository = None
        self._user_repository = None
        self._game_service = None
        self._user_service = None
        self._app = app
        if app:
            db.init_app(app)

    def get_game_repository(self):
        if self._game_repository is None:
            self._game_repository = GameRepository()
        return self._game_repository

    def get_user_repository(self):
        if self._user_repository is None:
            self._user_repository = UserRepository()
        return self._user_repository

    def get_game_service(self):
        if self._game_service is None:
            self._game_service = GameServiceImplement(self.get_game_repository())
        return self._game_service

    def get_user_service(self):
        if self._user_service is None:
            self._user_service = UserServiceImplement(self.get_user_repository())
        return self._user_service