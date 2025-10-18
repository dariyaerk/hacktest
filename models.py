from pydantic import BaseModel, Field
from typing import Optional, List

class Place(BaseModel):
    id: str
    name: str
    region: str
    address: Optional[str] = None
    lat: Optional[float] = None
    lon: Optional[float] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    website: Optional[str] = None
    instagram: Optional[str] = None
    category_raw: Optional[str] = None
    price_min_kzt: Optional[int] = None
    price_max_kzt: Optional[int] = None
    capacity: Optional[int] = None
    photos_count: int = 0
    rating_avg: Optional[float] = None
    rating_count: Optional[int] = None
    mentions: int = 0

    segment: Optional[str] = None           # lux_glamping, eco, etc.
    priority_score: Optional[float] = None  # 1..10
    priority_tier: Optional[str] = None     # hot/warm/cold

class BatchResult(BaseModel):
    total: int = 0
    new: int = 0
    updated: int = 0
    regions: List[str] = Field(default_factory=list)
