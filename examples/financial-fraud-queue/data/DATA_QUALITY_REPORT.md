# Financial case audit and data quality report — v1.0.0

## Scope
This audit covers the synthetic card-not-present fraud investigation case. It checks structural consistency, target separation, keys, joins, source reconciliation, chronology, evaluator controls and package separation. It does not establish real-world validity.

## Dataset profile
- 12,000 synthetic customer profiles and 900 synthetic merchants.
- 90,000 historical authorisation-time transaction rows (January–October 2025).
- 12,000 unlabelled scoring rows (November 2025).
- Historical fraud labels are included only in `historical_training.csv`; scoring labels and loss outcomes are withheld from participants.
- Historical synthetic fraud prevalence: approximately 1.63% (1,468/90,000).
- Hidden scoring synthetic fraud prevalence: approximately 1.62% (194/12,000).
- Hidden scoring fraud loss total: MYR 15,722.36. These figures are benchmark outcomes, not real-world estimates.

## Checks performed
1. Historical and scoring row counts match the declared 90,000 and 12,000.
2. `confirmed_fraud` exists in historical training and is absent from the scoring snapshot.
3. Transaction IDs are unique within each dataset.
4. Historical and scoring transaction IDs are disjoint.
5. All customer foreign keys resolve.
6. All merchant foreign keys resolve.
7. Device source extract keys are unique.
8. Historical device/IP fields reconcile exactly to the device extract.
9. Scoring device/IP fields reconcile exactly to the scoring device extract.
10. Scoring timestamps occur after the historical period.
11. Required operating policy fields are present.

All 11 participant validation checks passed. Six evaluator unit tests passed: valid submission, duplicate transaction, unknown transaction, capacity breach, invalid probability and invalid replay key. Both ZIP archives passed integrity checks.

The Clarify repository validator also passed seven checks: JSON parsing/schema references, Markdown links, core skills, Rust workspace crate presence, declared dependency and conflict-marker scan. Rust compilation, formatting and Clippy were not run; static repository validation is not a substitute for a Rust toolchain.

## Important design decisions and caveats
- The historical label is intentionally present for supervised learning. `fraud_loss_amount` is an outcome field and must not be used as a predictor.
- The scoring file has no outcome labels. Evaluator-only truth is stored separately.
- `event_month` is for chronological splitting only and must not be treated as a predictive feature.
- Device extracts duplicate selected fields already present in transaction tables; they are reconciliation sources, not additional independent evidence.
- `merchant_baseline_risk` is a synthetic pre-authorisation signal. Treat it as a feature only with clear lineage and sensitivity checks.
- The 180-case review capacity applies to the entire 30-day scoring batch, not 180 cases per day.
- The 65% recovery rate, MYR 6 review cost and MYR 2 false-positive friction are fixed teaching assumptions. They are not empirical bank economics.
- The scoring truth is synthetic and generated from a known probabilistic mechanism. Do not interpret measured performance as evidence of production effectiveness.
- No automatic decline, block, freeze or customer action is permitted. Human investigation remains mandatory.

## Participant/evaluator separation
The participant archive contains no hidden scoring truth, evaluator script, scoring protocol or answer card. The evaluator archive contains those materials. Keep the evaluator archive private when distributing the exercise.

## Reproducibility
The base dataset is a frozen synthetic snapshot generated with seed `20261231`. A complete base-data generator is not included in the participant package. Evaluator truth is supplied as a fixed snapshot; this release does not claim that the base dataset can be regenerated from participant files alone.
