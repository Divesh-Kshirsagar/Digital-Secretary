from pydantic import BaseModel, ConfigDict
import uuid
from datetime import datetime
from typing import Optional, List, Dict, Any
from .models import SubscriptionStatus

class FeatureRead(BaseModel):
    id: uuid.UUID
    name: str
    slug: str
    description: Optional[str] = None
    model_config = ConfigDict(from_attributes=True)

class PlanFeatureRead(BaseModel):
    id: uuid.UUID
    plan_id: uuid.UUID
    feature_id: uuid.UUID
    limit: int
    enabled: bool
    feature: Optional[FeatureRead] = None
    model_config = ConfigDict(from_attributes=True)

class PlanRead(BaseModel):
    id: uuid.UUID
    name: str
    slug: str
    description: Optional[str] = None
    price_monthly: int
    price_yearly: int
    currency: str
    is_active: bool
    plan_features: List[PlanFeatureRead] = []
    created_at: datetime
    updated_at: datetime
    model_config = ConfigDict(from_attributes=True)

class CustomerRead(BaseModel):
    id: uuid.UUID
    user_id: uuid.UUID
    organization_id: Optional[uuid.UUID] = None
    email: str
    created_at: datetime
    updated_at: datetime
    model_config = ConfigDict(from_attributes=True)

class SubscriptionRead(BaseModel):
    id: uuid.UUID
    customer_id: uuid.UUID
    plan_id: uuid.UUID
    status: SubscriptionStatus
    trial_start: Optional[datetime] = None
    trial_end: Optional[datetime] = None
    current_period_start: Optional[datetime] = None
    current_period_end: Optional[datetime] = None
    plan: Optional[PlanRead] = None
    created_at: datetime
    updated_at: datetime
    model_config = ConfigDict(from_attributes=True)

class EntitlementsRead(BaseModel):
    plan_slug: Optional[str] = None
    status: Optional[SubscriptionStatus] = None
    features: Dict[str, bool] = {}
    limits: Dict[str, int] = {}
