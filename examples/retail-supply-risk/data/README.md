# Retail Supply Risk — Seed Datasets

| File | Purpose |
|------|---------|
| `nodes.csv` | DC/store nodes with on-hand, velocity, promo uplift & cover days |
| `lead_time_history.csv` | Right-censored supplier lead times (`event_observed` 0=cancel/partial) |

Loaded by `mvp/db.py` on `init_db()`.
