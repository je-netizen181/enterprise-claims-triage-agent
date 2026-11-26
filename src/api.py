from fastapi import FastAPI
from pydantic import BaseModel
from src.agent import triage_claim
from src.schemas import TriageDecision

app = FastAPI(title="Enterprise Claims Triage Agent", version="1.0.0")
METRICS = {"total_claims": 0, "auto_approved": 0, "human_review": 0, "auto_rejected": 0, "total_cost_usd": 0.0}


class ClaimRequest(BaseModel):
    claim_text: str


@app.post("/triage", response_model=TriageDecision)
def run_triage(req: ClaimRequest):
    decision = triage_claim(req.claim_text)
    METRICS["total_claims"] += 1
    METRICS["total_cost_usd"] = round(METRICS["total_cost_usd"] + decision.estimated_cost_usd, 6)
    if decision.routing_outcome == "AUTO_APPROVE":
        METRICS["auto_approved"] += 1
    elif decision.routing_outcome == "HUMAN_REVIEW":
        METRICS["human_review"] += 1
    else:
        METRICS["auto_rejected"] += 1
    return decision


@app.get("/metrics")
def get_metrics():
    return METRICS
