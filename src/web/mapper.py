from domain.model import GameBoard, Game, GameStatus
from web.model import GameBoardWeb, GameWeb


def domain_to_web_board(domain_board):
    return GameBoardWeb(grid=domain_board.grid)


def web_to_domain_board(web_board):
    return GameBoard(grid=web_board.grid)


def domain_to_web_game(domain_game):
    return GameWeb(
        id=domain_game.id,
        board=domain_to_web_board(domain_game.board),
        status=domain_game.status.value,
        player_x_id=domain_game.player_x_id,
        player_o_id=domain_game.player_o_id,
        is_pvp=domain_game.is_pvp
    )


def web_to_domain_game(web_game):
    return Game(
        id=web_game.id,
        board=web_to_domain_board(web_game.board),
        status=GameStatus(web_game.status) if web_game.status else GameStatus.WAITING_FOR_PLAYERS,
        player_x_id=web_game.player_x_id,
        player_o_id=web_game.player_o_id,
        is_pvp=web_game.is_pvp
    )