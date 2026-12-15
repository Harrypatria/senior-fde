# Customer Discovery Brief: Retail Supply Risk & Dynamic Allocation

## 1. Customer Context & Why Off-the-Shelf SaaS Failed

- **Organization**: Multi-banner grocery and general merchandise retailer operating regional DCs and 120+ stores.
- **Why generic inventory SaaS failed**:
  - Assumed continuous supplier fill rates; ignored **right-censored lead times** when POs are cancelled mid-transit or partially received.
  - Did not model **promotion-driven demand shocks** together with carrier ETA variance, producing duplicate replenishment tickets on EDI retries.
- **OT / IT Inputs**: store POS velocity, DC on-hand, ASN ETAs, supplier OTIF scores, promotion calendar.
- **ERP**: SAP-style purchase order / transfer order bridge rate-limited at **20 req/min**.

## 2. Primary Operational Bottleneck

Stockouts on promoted SKUs cost **£8k–£25k/day** in lost margin and substitution leakage; expedited carrier premiums add 12–18% logistics cost when alerts fire too late.

## 3. Target Outcome (MVP)

Compute SKU-node risk scores from censored lead-time history and live demand velocity, suppress duplicate transfer orders on EDI replay, and queue rate-limited ERP transfer orders when projected days-of-supply falls below promotion cover threshold.
