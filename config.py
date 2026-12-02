"""Configuração do FitFlow. Segredos e URL do banco vêm de variáveis de ambiente."""
import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-troque-em-producao")
    # Local: SQLite. Online (Render): DATABASE_URL aponta para o PostgreSQL.
    DATABASE_URL = os.environ.get("DATABASE_URL", "sqlite:///fitflow.db")
    CSRF_ENABLED = True
    AUTO_SEED = os.environ.get("AUTO_SEED", "1") == "1"
    SHOW_DEMO_HINT = os.environ.get("SHOW_DEMO_HINT", "1") == "1"
    TIMEZONE = os.environ.get("APP_TIMEZONE", "America/Fortaleza")
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = os.environ.get("SESSION_COOKIE_SECURE", "0") == "1"
