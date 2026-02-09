from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
from enum import Enum

class RewardType(str, Enum):
    XP = "XP"
    CHECKOUT = "CHECKOUT"
    GOLD = "GOLD"

class RewardRequest(BaseModel):
    """
    Input schema for /reward/decide endpoint
    """
    txn_id: str = Field(..., description="Transaction ID")
    user_id: str = Field(..., description="User ID")
    merchant_id: str = Field(..., description="Merchant ID")
    amount: float = Field(..., gt=0, description="Transaction amount")
    txn_type: str = Field(..., description="Transaction type")
    ts: datetime = Field(..., description="Transaction timestamp")

class RewardResponse(BaseModel):
    """
    Output schema for /reward/decide endpoint
    """
    decision_id: str = Field(..., description="Unique decision ID (UUID)")
    policy_version: str = Field(..., description="Policy version used")
    reward_type: RewardType = Field(..., description="Type of reward given")
    reward_value: int = Field(..., description="Reward value")
    xp: int = Field(..., description="XP points awarded")
    reason_codes: List[str] = Field(default_factory=list, description="Reason codes for the decision")
    meta: dict = Field(default_factory=dict, description="Additional metadata")
