from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from src.schemas import ClaimExtraction, TriageDecision
from src.tools import calculate_payout_eur, lookup_policy_and_fraud

load_dotenv()

FAST_MODEL_ID = "gemini-3.1-flash-lite-preview"
FRONTIER_MODEL_ID = "gemini-3-flash-preview"

fast_extractor = ChatGoogleGenerativeAI(model=FAST_MODEL_ID, temperature=0).with_structured_output(ClaimExtraction)
frontier_extractor = ChatGoogleGenerativeAI(model=FRONTIER_MODEL_ID, temperature=0).with_structured_output(ClaimExtraction)

EXTRACTION_SYSTEM_PROMPT = (
    "You are an enterprise insurance claim intake parser. Extract structured fields accurately. "
    "Lower your confidence_score below 0.85 if the narrative is ambiguous, contradictory, or missing key facts."
)


def triage_claim(raw_text: str, force_model: str | None = None) -> TriageDecision:
    messages = [SystemMessage(content=EXTRACTION_SYSTEM_PROMPT), HumanMessage(content=raw_text)]
    extraction = fast_extractor.invoke(messages)
    model_used = FAST_MODEL_ID
    est_cost = 0.0004
    if extraction.confidence_score < 0.85 and force_model != FAST_MODEL_ID:
        extraction = frontier_extractor.invoke(messages)
        model_used = f"{FAST_MODEL_ID} -> {FRONTIER_MODEL_ID}"
        est_cost = 0.0035

    policy_info = lookup_policy_and_fraud(extraction.policy_id, extraction.days_since_purchase)
    if not policy_info["found"] or not policy_info["active"]:
        return TriageDecision(
            claim=extraction,
            policy_active=False,
            fraud_flag=policy_info["fraud_flag"],
            estimated_payout_eur=0.0,
            routing_outcome="AUTO_REJECT",
            reason="Policy not found or inactive.",
            model_used=model_used,
            estimated_cost_usd=est_cost,
        )

    payout = calculate_payout_eur(
        extraction.incident_type,
        policy_info["deductible_eur"],
        policy_info["max_payout_eur"],
    )
    if policy_info["fraud_flag"]:
        outcome, reason = "HUMAN_REVIEW", "Escalated: Fraud/velocity anomaly detected."
    elif payout > 150.0:
        outcome, reason = "HUMAN_REVIEW", f"Escalated: Net payout (€{payout}) exceeds €150 auto-approval cap."
    elif extraction.confidence_score < 0.90 or extraction.incident_type == "unknown":
        outcome, reason = "HUMAN_REVIEW", f"Escalated: Low extraction confidence ({extraction.confidence_score:.2f})."
    else:
        outcome, reason = "AUTO_APPROVE", f"Auto-approved within €150 threshold (net payout: €{payout})."

    return TriageDecision(
        claim=extraction,
        policy_active=True,
        fraud_flag=policy_info["fraud_flag"],
        estimated_payout_eur=payout,
        routing_outcome=outcome,
        reason=reason,
        model_used=model_used,
        estimated_cost_usd=est_cost,
    )