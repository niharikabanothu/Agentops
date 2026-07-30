"""Central configuration loaded from environment variables (.env)."""
import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    anthropic_api_key: str = os.getenv("ANTHROPIC_API_KEY", "")
    llm_model: str = os.getenv("LLM_MODEL", "claude-sonnet-4-6")
    database_url: str = os.getenv("DATABASE_URL", "sqlite:///./tickets.db")
    vector_db_dir: str = os.getenv("VECTOR_DB_DIR", "./chroma_store")
    knowledge_base_dir: str = os.getenv("KNOWLEDGE_BASE_DIR", "./data/knowledge_base")


settings = Settings()
