class GameService:
    """Интерфейс игрового сервиса"""

    def get_next_move(self, game):
        """Получить следующий ход (для игры с компьютером)"""
        raise NotImplementedError

    def validate_board(self, game, new_board):
        """Валидация игрового поля"""
        raise NotImplementedError

    def is_game_over(self, board):
        """Проверка окончания игры"""
        raise NotImplementedError

    def get_game(self, game_id):
        """Получить игру по UUID"""
        raise NotImplementedError

    def save_game(self, game):
        """Сохранить игру"""
        raise NotImplementedError

    def get_available_games(self):
        """Получить список доступных игр (ожидающих игроков)"""
        raise NotImplementedError

    def create_game(self, player_id, is_pvp=False):
        """Создать новую игру"""
        raise NotImplementedError

    def join_game(self, game_id, player_id):
        """Присоединиться к игре"""
        raise NotImplementedError

    def make_move(self, game_id, player_id, new_board):
        """Сделать ход в игре"""
        raise NotImplementedError