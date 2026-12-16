# Enterprise Claims Triage Agent (HITL + Automated Eval Harness)

[![LLM Eval Regression Gate](https://github.com/je-netizen181/enterprise-claims-triage-agent/actions/workflows/eval-ci.yml/badge.svg)](https://github.com/je-netizen181/enterprise-claims-triage-agent/actions/workflows/eval-ci.yml)

An agentic workflow prototype that automates mobile device protection & insurance claim triage while enforcing deterministic financial guardrails and human-in-the-loop (HITL) escalation.

## Business Problem & Architecture
Enterprise insurers and telco device-protection programs face high manual review costs on routine claims, yet cannot risk LLM hallucinations on high-value payouts.

`Unstructured Claim` ➔ `Pydantic Extraction` ➔ `Policy & Fraud Tool Lookup` ➔ `Confidence & €150 Threshold Gate` ➔ `Auto-Approve OR Human Escalation`

## Key Engineering Highlights
- **Zero-Hallucination Math:** Coverage deductibles and payout caps are computed via deterministic Python tools, never LLM arithmetic.
- **Hybrid Model Routing:** Uses low-latency Gemini Flash-Lite (`gemini-3.1-flash-lite-preview`) for routine intake and escalates ambiguous edge cases (`confidence < 0.85`) to Gemini Flash (`gemini-3-flash-preview`).
- **CI/CD Regression Gate:** GitHub Actions runs `pytest` over `evals/golden_dataset.json` on every commit to block prompt regressions.
- **Observability:** FastAPI `/metrics` endpoint tracks token spend, escalation rates, and routing outcomes per request.

---

### High-Level Architecture

```text
Incoming Claim / Request
        │
        ▼
[Structured Intake & Validation]  (Pydantic schema + input checks)
        │
        ▼
[Confidence-Based Model Router]   (Lightweight/fast path vs. deeper reasoning path)
        │
        ▼
[Deterministic Policy Guardrails] (Hard business thresholds, anomaly/fraud rules)
        │
   ┌────┴────┐
   ▼         ▼
Auto-Triage  HITL Escalation Queue (with audit trail & structured summary)
