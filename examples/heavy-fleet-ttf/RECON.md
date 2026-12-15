# OT/IT Semantic Ontology & Fleet Telemetry Reconnaissance

## 1. Cross-Industry Asset Ontology

- **Unified Hierarchy**: Sector (MINING | AGRICULTURE | OIL_GAS | CONSTRUCTION) -> Site / Spread -> HeavyAsset (asset_id) -> CriticalSubAssembly (FinalDrive | RotorDrive | TriplexPump | MainHydraulicPump) -> ERPMaterial (spare_part_code).
- **Sensor & Telematics Quirks**:
  - Cold-start idle warmups (load_factor_pct < 15) produce transient hydraulic viscosity spikes and must be tagged IDLE_WARMUP rather than triggering severe degradation.
  - Severe duty regime triggers when vibration_rms_mms > 4.5 OR (oil_temp_c > 82.0 AND load_factor_pct > 80).

## 2. Legacy ERP / CMMS Bridge Quirks

- **Rate Limit**: Hard ceiling of 15 req/min (HTTP 429 on burst).
- **Offline Replay Deduplication**: Remote field gateways flush buffered telemetry upon regaining signal; ERP bridge must suppress duplicate open work orders per asset_id.
