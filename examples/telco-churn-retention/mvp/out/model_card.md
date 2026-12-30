# Model Card - Telco Churn Retention

## Target
30-day churn probability at the 31 Jan 2026 scoring cutoff. Decision horizon is Feb 2026.

## Features
See SRD SYS-03 feature allowlist. Post-decision fields explicitly forbidden.

## Validation
- Time-held split: train Jan-Sep 2025, test Oct-Nov 2025 (45000 / 10000 rows).
- AUC: 0.756
- Brier score: 0.086

## Uplift estimates (randomised experiment)
| service_type_segment   | offer_id   |   uplift_mean |   uplift_lo |   uplift_hi | inconclusive   |   n_control |   n_arm |
|:-----------------------|:-----------|--------------:|------------:|------------:|:---------------|------------:|--------:|
| broadband_basic        | O10        |        0.0569 |      0.0387 |      0.0745 | False          |         764 |     394 |
| broadband_basic        | O15        |        0.0549 |      0.0379 |      0.0734 | False          |         764 |     420 |
| broadband_basic        | O25        |        0.0526 |      0.0358 |      0.0733 | False          |         764 |     430 |
| converged              | O10        |        0.0209 |     -0.0019 |      0.0434 | True           |         689 |     373 |
| converged              | O15        |        0.0282 |      0.0090 |      0.0520 | False          |         689 |     362 |
| converged              | O25        |        0.0526 |      0.0368 |      0.0695 | False          |         689 |     382 |
| mobile_basic           | O10        |        0.0183 |     -0.0036 |      0.0402 | True           |         873 |     460 |
| mobile_basic           | O15        |        0.0332 |      0.0155 |      0.0501 | False          |         873 |     461 |
| mobile_basic           | O25        |        0.0512 |      0.0378 |      0.0666 | False          |         873 |     443 |
| mobile_plus            | O10        |        0.0367 |      0.0165 |      0.0551 | False          |         922 |     522 |
| mobile_plus            | O15        |        0.0371 |      0.0180 |      0.0547 | False          |         922 |     519 |
| mobile_plus            | O25        |        0.0555 |      0.0398 |      0.0695 | False          |         922 |     498 |

## Limitations
- Synthetic data only. No real operator or customer represented.
- Uplift CIs from 300-iter customer-level bootstrap; not a formal hypothesis test.
- Observational correlations outside the randomised experiment are not treated as causal.

## Fairness and intended use
- Policy flags (consent, vulnerability, open complaint) are enforced as hard gates, not model features.
- Network-driven cases are routed to the service queue, not discounted.
- Intended for human review of a prioritised contact list; never an automated send.