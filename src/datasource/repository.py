from datasource.database import db
from datasource.model import GameDB
import uuid


class GameRepository:

    def save(self, domain_game):
        # Явно преобразуем UUID в строку
        game_id = str(domain_game.id) if isinstance(domain_game.id, uuid.UUID) else domain_game.id

        existing = db.session.get(GameDB, game_id)

        if existing:
            # Обновляем существующую игру
            existing.board.grid = domain_game.board.grid
            existing.status = domain_game.status.value
            existing.player_x_id = domain_game.player_x_id
            existing.player_o_id = domain_game.player_o_id
            existing.is_pvp = domain_game.is_pvp
        else:
            game_db = GameDB.from_domain(domain_game)
            db.session.add(game_db)

        try:
            db.session.commit()
        except Exception as e:
            db.session.rollback()
            raise e

    def get(self, game_id):
        if isinstance(game_id, str):
            game_id = uuid.UUID(game_id)
        game_db = db.session.get(GameDB, game_id)
        if game_db is None:
            return None
        return game_db.to_domain()

    def delete(self, game_id):
        if isinstance(game_id, str):
            game_id = uuid.UUID(game_id)
        game_db = db.session.get(GameDB, game_id)
        if game_db:
            db.session.delete(game_db)
            db.session.commit()

    def get_all(self):
        games_db = db.session.query(GameDB).all()
        return [game.to_domain() for game in games_db]