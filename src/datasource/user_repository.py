from datasource.database import db
from datasource.model import UserDB
from uuid import UUID


class UserRepository:
    """
    Репозиторий для работы с пользователями через SQLAlchemy
    """
    
    def save(self, domain_user):
        # Сохраняет пользователя в БД

        existing = db.session.get(UserDB, domain_user.id)
        
        if existing:
            # Обновляем существующего пользователя
            existing.login = domain_user.login
            existing.password = domain_user.password
        else:
            # Создаём нового пользователя
            user_db = UserDB.from_domain(domain_user)
            db.session.add(user_db)
        
        try:
            db.session.commit()
        except Exception as e:
            db.session.rollback()
            raise e
    
    def get(self, user_id):
        # Получает пользователя по UUID или None
    
        if isinstance(user_id, str):
            user_id = UUID(user_id)
        user_db = db.session.get(UserDB, user_id)
        if user_db is None:
            return None
        return user_db.to_domain()
    
    def get_by_login(self, login):
        # Получает пользователя по логину/None
        
        user_db = db.session.query(UserDB).filter_by(login=login).first()
        if user_db is None:
            return None
        return user_db.to_domain()
    
    def login_exists(self, login):
        # Проверяет, существует ли пользователь с таким логином

        return db.session.query(UserDB).filter_by(login=login).first() is not None