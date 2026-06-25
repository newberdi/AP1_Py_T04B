from uuid import uuid4
from domain.model import GameBoard, Game, GameStatus
from domain.interface import GameService


class GameServiceImplement(GameService):
    """сервис + c поддержкой PvP"""

    PLAYER = 1
    COMPUTER = -1
    EMPTY = 0

    def __init__(self, repository):
        self._repository = repository

    def get_game(self, game_id):
        return self._repository.get(game_id)

    def save_game(self, game):
        self._repository.save(game)

    def validate_board(self, game, new_board):
        old_grid = game.board.grid
        new_grid = new_board.grid

        changes = 0
        for i in range(3):
            for j in range(3):
                old_val = old_grid[i][j]
                new_val = new_grid[i][j]
                if old_val != new_val:
                    if old_val != self.EMPTY:
                        raise ValueError(f"Некорректный ход: клетка ({i},{j}) уже занята")
                    changes += 1

        if changes != 1:
            raise ValueError(f"Некорректный ход: требуется ровно один новый ход, найдено {changes}")


    def is_game_over(self, board):
        winner = self._get_winner(board)
        if winner is not None:
            return winner
        if self._is_draw(board):
            return 0
        return None

    def _get_winner(self, board):
        # Возвращает PLAYER / COMPUTER / None
        g = board.grid
        lines = [
            # Строки
            [g[0][0], g[0][1], g[0][2]],
            [g[1][0], g[1][1], g[1][2]],
            [g[2][0], g[2][1], g[2][2]],
            # Столбцы
            [g[0][0], g[1][0], g[2][0]],
            [g[0][1], g[1][1], g[2][1]],
            [g[0][2], g[1][2], g[2][2]],
            # Диагонали
            [g[0][0], g[1][1], g[2][2]],
            [g[0][2], g[1][1], g[2][0]],
        ]
        for line in lines:
            if line[0] != self.EMPTY and line[0] == line[1] == line[2]:
                return line[0]
        return None

    def _is_draw(self, board):
        for row in board.grid:
            if self.EMPTY in row:
                return False
        return True


    def create_game(self, player_id, is_pvp=False):
        empty_grid = ((0, 0, 0), (0, 0, 0), (0, 0, 0))
        board = GameBoard(grid=empty_grid)

        if is_pvp:
            game = Game(
                id=uuid4(), board=board,
                status=GameStatus.WAITING_FOR_PLAYERS,
                player_x_id=player_id, player_o_id=None, is_pvp=True
            )
        else:
            # играем с компом
            game = Game(
                id=uuid4(), board=board,
                status=GameStatus.PLAYER_X_TURN,
                player_x_id=player_id, player_o_id=None, is_pvp=False
            )

        self._repository.save(game)
        return game

    # ПРИСОЕДИНЕНИЕ
    def join_game(self, game_id, player_id):
        game = self._repository.get(game_id)
        if game is None:
            raise ValueError("Игра не найдена")
        if not game.is_pvp:
            raise ValueError("Нельзя присоединиться к игре против компьютера")
        if game.status != GameStatus.WAITING_FOR_PLAYERS:
            raise ValueError("Игра уже началась или завершена")
        if player_id == game.player_x_id:
            raise ValueError("Нельзя присоединиться к своей же игре")

        updated_game = Game(
            id=game.id, board=game.board,
            status=GameStatus.PLAYER_X_TURN,
            player_x_id=game.player_x_id, player_o_id=player_id, is_pvp=True
        )
        self._repository.save(updated_game)
        return updated_game

    # ХОД
    def make_move(self, game_id, player_id, new_board):
        game = self._repository.get(game_id)
        if game is None:
            raise ValueError("Игра не найдена")
        if game.status in [GameStatus.PLAYER_X_WINS, GameStatus.PLAYER_O_WINS, GameStatus.DRAW]:
            raise ValueError("Игра уже окончена")

        player_symbol = game.get_player_symbol(player_id)
        if player_symbol is None:
            raise ValueError("Вы не участвуете в этой игре")
        if game.get_current_player_id() != player_id:
            raise ValueError("Сейчас не ваш ход")

        self.validate_board(game, new_board)
        winner = self.is_game_over(new_board)

        if winner is not None:
            if winner == 0:
                new_status = GameStatus.DRAW
            elif winner == 1:
                new_status = GameStatus.PLAYER_X_WINS
            else:
                new_status = GameStatus.PLAYER_O_WINS

            updated_game = Game(
                id=game.id, board=new_board, status=new_status,
                player_x_id=game.player_x_id, player_o_id=game.player_o_id, is_pvp=game.is_pvp
            )
        else:
            if game.status == GameStatus.PLAYER_X_TURN:
                if game.is_pvp:
                    new_status = GameStatus.PLAYER_O_TURN
                    updated_game = Game(
                        id=game.id, board=new_board, status=new_status,
                        player_x_id=game.player_x_id, player_o_id=game.player_o_id, is_pvp=True
                    )
                else:
                    temp_game = Game(
                        id=game.id, board=new_board, status=game.status,
                        player_x_id=game.player_x_id, player_o_id=game.player_o_id, is_pvp=False
                    )
                    updated_game = self._computer_move(temp_game)
            else:
                new_status = GameStatus.PLAYER_X_TURN
                updated_game = Game(
                    id=game.id, board=new_board, status=new_status,
                    player_x_id=game.player_x_id, player_o_id=game.player_o_id, is_pvp=game.is_pvp
                )

        self._repository.save(updated_game)
        return updated_game

    # ХОД КОМПЬЮТЕРА
    def _computer_move(self, game):
        best_score = float("-inf")
        best_move = None

        for move in self._get_empty_cells(game.board):
            new_grid = self._apply_move(game.board.grid, move[0], move[1], self.COMPUTER)
            score = self._minimax(new_grid, 0, False)
            if score > best_score:
                best_score = score
                best_move = move

        if best_move is None:
            return game

        new_grid = self._apply_move(game.board.grid, best_move[0], best_move[1], self.COMPUTER)
        new_board = GameBoard(grid=new_grid)

        winner = self.is_game_over(new_board)
        if winner is not None:
            if winner == 0:
                new_status = GameStatus.DRAW
            elif winner == 1:
                new_status = GameStatus.PLAYER_X_WINS
            else:
                new_status = GameStatus.PLAYER_O_WINS
        else:
            new_status = GameStatus.PLAYER_X_TURN

        return Game(
            id=game.id, board=new_board, status=new_status,
            player_x_id=game.player_x_id, player_o_id=game.player_o_id, is_pvp=False
        )

    # ДОСТУПНЫЕ ИГРЫ
    def get_available_games(self):
        all_games = self._repository.get_all()
        return [g for g in all_games if g.status == GameStatus.WAITING_FOR_PLAYERS]

 
    def get_next_move(self, game):
        if game.is_pvp:
            raise ValueError("get_next_move недоступен для PvP-игр")
        if self.is_game_over(game.board) is not None:
            raise ValueError("Игра уже окончена")
        return self._computer_move(game)

    def _get_empty_cells(self, board):
        cells = []
        for i in range(3):
            for j in range(3):
                if board.grid[i][j] == self.EMPTY:
                    cells.append((i, j))
        return cells

    def _apply_move(self, grid, row, col, player):
        new_grid = list(list(r) for r in grid)
        new_grid[row][col] = player
        return tuple(tuple(r) for r in new_grid)

    def _minimax(self, grid, depth, is_maximizing):
        temp_board = GameBoard(grid=grid)
        winner = self._get_winner(temp_board)

        if winner == self.COMPUTER:
            return 10 - depth
        if winner == self.PLAYER:
            return depth - 10
        if self._is_draw(temp_board):
            return 0

        if is_maximizing:
            best = float("-inf")
            for cell in self._get_empty_cells(temp_board):
                new_grid = self._apply_move(grid, cell[0], cell[1], self.COMPUTER)
                score = self._minimax(new_grid, depth + 1, False)
                if score > best:
                    best = score
            return best
        else:
            best = float("inf")
            for cell in self._get_empty_cells(temp_board):
                new_grid = self._apply_move(grid, cell[0], cell[1], self.PLAYER)
                score = self._minimax(new_grid, depth + 1, True)
                if score < best:
                    best = score
            return best