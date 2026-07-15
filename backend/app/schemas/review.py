from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime


class ReviewBase(BaseModel):
    review_id: str
    product_id: str
    product_title: Optional[str] = None
    rating: float
    review_text: str
    review_title: Optional[str] = None
    reviewer_id: Optional[str] = None
    verified_purchase: bool = False
    helpful_votes: int = 0
    review_date: Optional[datetime] = None
    source: str = "amazon"
    raw_category: Optional[str] = None
    havells_category: Optional[str] = None


class ReviewWithAnalysis(ReviewBase):
    cleaned_text: Optional[str] = None
    language: Optional[str] = None
    aspects: List[Dict[str, Any]] = Field(default_factory=list)
    sentiment: Optional[Dict[str, Any]] = None
    embedding_id: Optional[str] = None
    is_spam: bool = False


class ProductBase(BaseModel):
    product_id: str
    title: str
    category: Optional[str] = None
    havells_category: Optional[str] = None
    brand: Optional[str] = None
    avg_rating: float = 0.0
    review_count: int = 0
    price: Optional[float] = None


class AspectResult(BaseModel):
    aspect: str
    sentiment: str
    confidence: float
    evidence: List[str] = Field(default_factory=list)
    review_ids: List[str] = Field(default_factory=list)


class TrendResult(BaseModel):
    aspect: str
    direction: str  # growing, declining, stable, emerging, spike
    period: str
    values: List[Dict[str, Any]] = Field(default_factory=list)
    confidence: float = 0.0


class RootCauseResult(BaseModel):
    cluster: str
    probable_causes: List[str]
    evidence: List[Dict[str, Any]] = Field(default_factory=list)
    confidence: float = 0.0
    review_count: int = 0


class RecommendationResult(BaseModel):
    title: str
    description: str
    priority: str  # critical, high, medium, low
    evidence: List[Dict[str, Any]] = Field(default_factory=list)
    affected_products: List[str] = Field(default_factory=list)
    estimated_impact: Optional[str] = None
