import os
from datetime import timedelta
from dotenv import load_dotenv

load_dotenv()


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key")
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "dev-jwt-secret-key")
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(days=7)

    USE_SQLITE = os.getenv("USE_SQLITE", "0") == "1"
    if USE_SQLITE:
        SQLALCHEMY_DATABASE_URI = "sqlite:///shop.db"
    else:
        SQLALCHEMY_DATABASE_URI = os.getenv(
            "DATABASE_URL", "postgresql+psycopg2://postgres:Mqhe2026@localhost:5432/shopdb"
        )

    SQLALCHEMY_TRACK_MODIFICATIONS = False

    FRONTEND_ORIGIN = os.getenv("FRONTEND_ORIGIN", "http://localhost:5173")
