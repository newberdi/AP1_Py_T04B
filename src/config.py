import os

class Config:
    # Строка подключения к PostgreSQL
    SQLALCHEMY_DATABASE_URI = os.getenv(
    "DATABASE_URL",
    "postgresql://tictactoe:tictactoe@localhost:5432/tictactoe"
    )

    SQLALCHEMY_TRACK_MODIFICATIONS = False