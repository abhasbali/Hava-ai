from sqlalchemy import (
    Column, String, Float, Integer, Boolean, DateTime, Text, JSON,
    ForeignKey, Index, func
)
from sqlalchemy.orm import DeclarativeBase, relationship
from datetime import datetime


class Base(DeclarativeBase):
    pass


class Review(Base):
    __tablename__ = "reviews"

    id = Column(Integer, primary_key=True, autoincrement=True)
    review_id = Column(String(255), unique=True, nullable=False, index=True)
    product_id = Column(String(255), ForeignKey("products.product_id"), index=True)
    rating = Column(Float, nullable=False)
    review_text = Column(Text, nullable=False)
    review_title = Column(Text)
    cleaned_text = Column(Text)
    reviewer_id = Column(String(255))
    verified_purchase = Column(Boolean, default=False)
    helpful_votes = Column(Integer, default=0)
    review_date = Column(DateTime)
    source = Column(String(50), default="amazon")
    raw_category = Column(String(500))
    havells_category = Column(String(255))
    language = Column(String(10))
    is_spam = Column(Boolean, default=False)
    embedding_id = Column(String(255))
    aspects = Column(JSON)
    sentiment = Column(JSON)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    product = relationship("Product", back_populates="reviews")

    __table_args__ = (
        Index("idx_review_date", "review_date"),
        Index("idx_havells_category", "havells_category"),
        Index("idx_rating", "rating"),
    )


class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, autoincrement=True)
    product_id = Column(String(255), unique=True, nullable=False, index=True)
    title = Column(Text)
    category = Column(String(500))
    havells_category = Column(String(255))
    brand = Column(String(255))
    avg_rating = Column(Float, default=0.0)
    review_count = Column(Integer, default=0)
    price = Column(Float)
    metadata_ = Column("metadata", JSON)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    reviews = relationship("Review", back_populates="product")


class AgentExecution(Base):
    __tablename__ = "agent_executions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    workflow_id = Column(String(255), index=True)
    trace_id = Column(String(255), index=True)
    agent_name = Column(String(100))
    task = Column(String(255))
    status = Column(String(50))
    input_payload = Column(JSON)
    output_payload = Column(JSON)
    execution_time_ms = Column(Float)
    error = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)


class Aspect(Base):
    __tablename__ = "aspects"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(255), unique=True, nullable=False)
    cluster_id = Column(Integer)
    keywords = Column(JSON)
    review_count = Column(Integer, default=0)
    avg_sentiment = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class Trend(Base):
    __tablename__ = "trends"

    id = Column(Integer, primary_key=True, autoincrement=True)
    aspect = Column(String(255))
    product_id = Column(String(255))
    period = Column(String(50))
    period_start = Column(DateTime)
    period_end = Column(DateTime)
    review_count = Column(Integer, default=0)
    avg_sentiment = Column(Float)
    complaint_count = Column(Integer, default=0)
    direction = Column(String(50))
    created_at = Column(DateTime, default=datetime.utcnow)
