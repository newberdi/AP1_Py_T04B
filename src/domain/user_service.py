from uuid import uuid4
from domain.model import User
from domain.user_interface import UserService

class UserServiceImplement(UserService):
    """Реализация сервиса авторизации"""
    
    def __init__(self, user_repository):
        self._repository = user_repository
    
    def register(self, signup_request):

        # Проверяем, не занят ли логин
        if self._repository.login_exists(signup_request.login):
            return None
        
        # Создаём пользователя
        user = User(
            id=uuid4(),
            login=signup_request.login,
            password=signup_request.password
        )
        
        # Сохраняем в БД
        self._repository.save(user)
        return user
    
    def authenticate(self, login, password):
        # Авторизует пользователя
        user = self._repository.get_by_login(login)
        if user is None:
            return None
        if user.password != password:
            return None
        return user.id
    
    def get_user(self, user_id):
        # Получает пользователя по UUID

        return self._repository.get(user_id)