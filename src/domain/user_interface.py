class UserService:
    """Интерфейс сервиса авторизации"""
    
    def register(self, signup_request):
        raise NotImplementedError
    
    def authenticate(self, login, password):
        raise NotImplementedError
    
    def get_user(self, user_id):
        raise NotImplementedError