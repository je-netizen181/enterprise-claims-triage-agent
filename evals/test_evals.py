import json
from pathlib import Path
import pytest
from src.agent import triage_claim

DATASET_PATH = Path(__file__).parent / "golden_dataset.json"
GOLDEN_CASES = json.loads(DATASET_PATH.read_text())


@pytest.mark.parametrize("case", GOLDEN_CASES, ids=[c["id"] for c in GOLDEN_CASES])
def test_claim_routing_accuracy(case):
    result = triage_claim(case["input"])
    assert result.claim.incident_type == case["expected_incident"], f"Failed extraction on {case['id']}"
    assert result.routing_outcome == case["expected_routing"], f"Failed routing on {case['id']}: {result.reason}"
