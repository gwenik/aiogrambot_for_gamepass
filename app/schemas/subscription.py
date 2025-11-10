from pydantic import BaseModel
from datetime import datetime
from typing import Optional
from app.database.models import SubscriptionTier


class SubscriptionCreate(BaseModel):
    user_id: int
    tier: SubscriptionTier
    end_date: Optional[datetime] = None
    auto_renew: bool = False


class SubscriptionUpdate(BaseModel):
    tier: Optional[SubscriptionTier] = None
    end_date: Optional[datetime] = None
    is_active: Optional[bool] = None
    auto_renew: Optional[bool] = None


class SubscriptionResponse(BaseModel):
    id: int
    user_id: int
    tier: SubscriptionTier
    start_date: datetime
    end_date: Optional[datetime]
    is_active: bool
    auto_renew: bool
    created_at: datetime

    class Config:
        from_attributes = True

