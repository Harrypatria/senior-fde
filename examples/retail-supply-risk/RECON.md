# Retail OT/IT Ontology & Integration Quirks

## 1. Semantic Ontology

- Hierarchy: Banner -> Region -> Node (DC | STORE) -> SKU -> Supplier.
- Demand quirks: promotion uplift must be isolated from baseline velocity; zero-sales days during store closure are **censored**, not treated as zero demand.

## 2. ERP / EDI Quirks

- Rate limit: 20 req/min on transfer-order API (HTTP 429).
- EDI ASN retries replay identical transfer requests; idempotency key required per (sku, node, promo_week).
