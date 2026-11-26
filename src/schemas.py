from typing import Literal, Optional
from pydantic import BaseModel, Field


class ClaimExtraction(BaseModel):
    policy_id: str = Field(..., description="Customer policy identifier, e.g. POL-1001")
    device_model: str = Field(..., description="Device brand and model reported")
    incident_type: Literal["screen_damage", "liquid_damage", "theft", "battery", "unknown"]
    incident_summary: str = Field(..., description="One-sentence factual summary of the claim")
    days_since_purchase: Optional[int] = Field(None, description="Days elapsed since device purchase")
    confidence_score: float = Field(..., ge=0.0, le=1.0, description="Model extraction confidence")


class TriageDecision(BaseModel):
    claim: ClaimExtraction
    policy_active: bool
    fraud_flag: bool
    estimated_payout_eur: float
    routing_outcome: Literal["AUTO_APPROVE", "HUMAN_REVIEW", "AUTO_REJECT"]
    reason: str
    model_used: str
    estimated_cost_usd: float