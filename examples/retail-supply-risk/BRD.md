# Business Requirements Document (BRD)

## 1. Executive Summary & Problem Statement

Promoted SKUs stock out across regional stores while generic inventory tools mishandle censored supplier lead times and EDI replays. This FDE deployment scores multi-node supply risk, respects promotion cover windows, and dispatches idempotent, rate-limited ERP transfer orders. Success: ≥ 7 days promotion cover signal with zero duplicate transfer tickets.

## 2. Business Goals & Success Metrics (KPIs)

| Goal | Baseline | Target (MVP) | Measurement Method |
| :--- | :--- | :--- | :--- |
| Promotion cover warning | < 48 hrs reactive | ≥ 7 days projected DOS | Risk score at alert |
| Censored lead-time utilization | 0% | 100% partial/cancel POs used | Lead-time dataset audit |
| Duplicate transfer orders on EDI replay | 5–12 per outage | 0 duplicates | Idempotency log |

## 3. User Roles & Personas

- **Store / DC Operations**: Source of on-hand and POS velocity.
- **Demand Planner**: Reviews risk scores and promotion cover.
- **Replenishment Analyst**: Approves queued transfer orders.
- **Enterprise ERP**: External endpoint capped at 20 req/min. Our worker dispatches at ≤ 15 req/min to leave headroom.

## 4. Scope Matrix

### In-Scope (MVP Phase 1)

- **REQ-01**: Lead-time risk model using right-censored PO history (cancel/partial = censored).
- **REQ-02**: Live risk API combining on-hand, velocity, and promotion uplift to projected days-of-supply (DOS).
- **REQ-03**: Governed transfer-order gate with depot/DC stock check and EDI replay deduplication.
- **REQ-04**: Rate-limited ERP worker (≤ 15 req/min, max 3 retries) and multi-node risk dashboard.

### Out-of-Scope (Explicitly Deferred)

- Full assortment optimization / price elasticity models (Phase 2).
- Automated supplier contract renegotiation.
- Real-time carrier GPS ingestion (Phase 2).

## 5. Assumptions & Operational Risks

- **Assumption**: ≥ 6 historical PO intervals per primary supplier lane. Seed data ships 6-8 per lane (LANE-DAIRY-A 8, LANE-BAKERY-B 6, LANE-GROCERY-C 6); P90 may be non-estimable on heavily-censored lanes and the API must return `null`.
- **Risk & Mitigation**: Weekend EDI bursts; mitigated by token-bucket queue at 15 req/min with 3-retry circuit breaker (buffer under 20/min ERP ceiling).
