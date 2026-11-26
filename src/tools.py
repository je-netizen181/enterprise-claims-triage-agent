POLICY_DB = {
    "POL-1001": {"active": True, "tier": "Plus", "deductible_eur": 29.0, "max_payout_eur": 900.0, "prior_claims_12m": 0},
    "POL-1002": {"active": True, "tier": "Standard", "deductible_eur": 79.0, "max_payout_eur": 600.0, "prior_claims_12m": 3},
    "POL-1003": {"active": False, "tier": "Standard", "deductible_eur": 79.0, "max_payout_eur": 600.0, "prior_claims_12m": 0},
}

REPAIR_COST_TABLE = {
    "screen_damage": 145.0,
    "battery": 89.0,
    "liquid_damage": 420.0,
    "theft": 850.0,
    "unknown": 0.0,
}


def lookup_policy_and_fraud(policy_id: str, days_since_purchase: int | None) -> dict:
    policy = POLICY_DB.get(policy_id.upper())
    if not policy:
        return {"found": False, "active": False, "fraud_flag": False, "deductible_eur": 0.0, "max_payout_eur": 0.0}

    early_claim = days_since_purchase is not None and days_since_purchase <= 7
    velocity_flag = policy["prior_claims_12m"] >= 3

    return {
        "found": True,
        "active": policy["active"],
        "fraud_flag": early_claim or velocity_flag,
        "deductible_eur": policy["deductible_eur"],
        "max_payout_eur": policy["max_payout_eur"],
    }


def calculate_payout_eur(incident_type: str, deductible_eur: float, max_payout_eur: float) -> float:
    gross_cost = REPAIR_COST_TABLE.get(incident_type, 0.0)
    if gross_cost <= deductible_eur:
        return 0.0
    return round(min(gross_cost - deductible_eur, max_payout_eur), 2)