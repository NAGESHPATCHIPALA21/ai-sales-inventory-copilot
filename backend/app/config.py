import os
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

# Load env variables from backend/.env or root
load_dotenv()
load_dotenv(dotenv_path=os.path.join(os.path.dirname(os.path.dirname(__file__)), ".env"))

# Helper to resolve relative SQLite path to the workspace root directory
def get_default_db_url() -> str:
    db_env = os.getenv("DATABASE_URL")
    if db_env:
        return db_env
    # Project root is parent of backend (which is parent of app)
    root_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    db_path = os.path.join(root_dir, "database.db").replace("\\", "/")
    return f"sqlite:///{db_path}"

class Settings(BaseSettings):
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
    DATABASE_URL: str = get_default_db_url()
    PORT: int = int(os.getenv("PORT", "8000"))
    HOST: str = os.getenv("HOST", "0.0.0.0")
    
    class Config:
        env_file = ".env"
        extra = "ignore"

settings = Settings()
