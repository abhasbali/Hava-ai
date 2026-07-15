from pydantic_settings import BaseSettings
from functools import lru_cache
from typing import Optional


class Settings(BaseSettings):
    APP_NAME: str = "HAVA"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    BACKEND_HOST: str = "0.0.0.0"
    BACKEND_PORT: int = 8000
    API_PREFIX: str = "/api/v1"

    OLLAMA_BASE_URL: str = "http://ollama:11434"
    OLLAMA_MODEL: str = "qwen2.5"
    OLLAMA_EMBED_MODEL: str = "bge-m3"

    POSTGRES_HOST: str = "postgres"
    POSTGRES_PORT: int = 5432
    POSTGRES_USER: str = "hava"
    POSTGRES_PASSWORD: str = "hava_secret_2024"
    POSTGRES_DB: str = "hava"

    NEO4J_URI: str = "bolt://neo4j:7687"
    NEO4J_USER: str = "neo4j"
    NEO4J_PASSWORD: str = "hava_neo4j_2024"

    QDRANT_HOST: str = "qdrant"
    QDRANT_PORT: int = 6333
    QDRANT_COLLECTION: str = "hava_reviews"

    DUCKDB_PATH: str = "/data/hava_analytics.duckdb"

    REDIS_HOST: str = "redis"
    REDIS_PORT: int = 6379
    REDIS_DB: int = 0

    LANGCHAIN_TRACING_V2: bool = True
    LANGCHAIN_API_KEY: Optional[str] = None
    LANGCHAIN_PROJECT: str = "hava"

    ORCHESTRATOR_PORT: int = 8010
    INGESTION_AGENT_PORT: int = 8011
    CLEANING_AGENT_PORT: int = 8012
    PRODUCT_RESOLUTION_AGENT_PORT: int = 8013
    ASPECT_DISCOVERY_AGENT_PORT: int = 8014
    SENTIMENT_AGENT_PORT: int = 8015
    EVIDENCE_AGENT_PORT: int = 8016
    TREND_AGENT_PORT: int = 8017
    ROOT_CAUSE_AGENT_PORT: int = 8018
    RECOMMENDATION_AGENT_PORT: int = 8019
    VERIFICATION_AGENT_PORT: int = 8020
    REPORT_AGENT_PORT: int = 8021
    CONVERSATION_AGENT_PORT: int = 8022

    @property
    def postgres_url(self) -> str:
        return f"postgresql+asyncpg://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"

    @property
    def postgres_sync_url(self) -> str:
        return f"postgresql://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"

    @property
    def redis_url(self) -> str:
        return f"redis://{self.REDIS_HOST}:{self.REDIS_PORT}/{self.REDIS_DB}"

    class Config:
        env_file = ".env"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    return Settings()
