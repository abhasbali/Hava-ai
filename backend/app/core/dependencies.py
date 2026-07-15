from typing import AsyncGenerator
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from redis.asyncio import Redis
from qdrant_client import QdrantClient
from neo4j import AsyncGraphDatabase
import duckdb
from backend.app.core.config import get_settings

settings = get_settings()

engine = create_async_engine(settings.postgres_url, echo=False, pool_size=20)
async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with async_session() as session:
        yield session


async def get_redis() -> Redis:
    return Redis.from_url(settings.redis_url, decode_responses=True)


def get_qdrant() -> QdrantClient:
    return QdrantClient(host=settings.QDRANT_HOST, port=settings.QDRANT_PORT)


def get_neo4j_driver():
    return AsyncGraphDatabase.driver(
        settings.NEO4J_URI,
        auth=(settings.NEO4J_USER, settings.NEO4J_PASSWORD),
    )


def get_duckdb():
    return duckdb.connect(settings.DUCKDB_PATH)
