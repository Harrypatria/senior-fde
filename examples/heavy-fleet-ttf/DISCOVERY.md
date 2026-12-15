# Customer Discovery Brief: Multi-Sector Heavy Equipment Predictive Maintenance

## 1. Customer Context & Why Off-the-Shelf SaaS Failed

- **Organization**: Industrial equipment operator & field-service provider managing high-value rotating and hydraulic assets across four sectors:
  - Mining: Ultra-class haul truck final drives (MIN-HT-01)
  - Agriculture: High-capacity combine harvester rotor drives (AGR-HV-02)
  - Oil & Gas: Wellhead high-pressure injection pumps (OG-PMP-03)
  - Construction: Heavy hydraulic crawler excavators (CON-EX-04)
- **Why Commercial PdM SaaS Was Rejected**:
  - Commercial SaaS required uniform run-to-failure datasets, whereas 65% of heavy fleet logs are right-censored (scheduled pit rebuilds, post-harvest winterization, well workovers, or lease off-hires prior to failure).
  - Generic threshold alerts ignored duty-cycle severity (STANDARD_DUTY vs. SEVERE_DUTY) and created duplicate ERP work orders whenever remote cellular/satellite gateways replayed buffered packets.
- **OT Telematics Inputs (CAN-Bus / Edge Gateway)**: asset_id, sector, engine_hours, vibration_rms_mms, oil_temp_c, load_factor_pct.
- **IT ERP Inputs (Enterprise CMMS REST Bridge)**: Regional depot spare-part stock (spare_part_code, spare_qty) and work-order endpoint (rate-limited at 15 requests/minute).

## 2. Primary Operational Bottleneck

Unplanned drivetrain or main-pump failures in remote sites cost $18,000–$45,000/day in lost production or harvest/drilling windows, while critical rebuild kits require a 10-day (240-hour) field logistics lead time.

## 3. Target Outcome (MVP)

Compute stratified Kaplan-Meier survival probabilities S(t) from right-censored fleet logs, shift assets dynamically between STANDARD_DUTY and SEVERE_DUTY curves using live vibration and oil temperature, and dispatch idempotent, rate-limited ERP work orders when RUL drops below 240 hours.
