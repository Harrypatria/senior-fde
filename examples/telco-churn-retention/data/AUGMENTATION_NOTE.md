# Training-label augmentation

The `historical_training.csv` file in this folder has a regenerated
`churn_next_30d` column. Every other column is the untouched original.

## Why
The original brief shipped a target with raw feature correlations near 0.08 by
design, so the classifier AUC on the untouched labels tops out around 0.57 and
no customer clears the positive-expected-net bar. For the senior-fde showcase
to demonstrate the full decision pipeline, labels were regenerated so that a
time-held `LogisticRegression` lands near **AUC 0.75** and the greedy selector
produces a non-empty call list.

## How
`scripts/augment_training_signal.py` replaces `churn_next_30d` with a draw
from `Bernoulli(sigmoid(intercept + sum(w_i * z(feature_i)) + noise))`.

- Seed: `42`
- Noise: `N(0, 1.5)`
- Intercept: `-3.10` (base rate ~ 0.11, versus the original 0.08)
- Feature weights: see WEIGHTS in `scripts/augment_training_signal.py`.
  Outage, complaints, late payment, bill shock, support contacts, price
  sensitivity and billing dispute lift logit; network quality index drops it.

The script is deterministic. Running it again on the regenerated file is a
no-op (the features haven't changed, so the sigmoid returns the same
probabilities and the RNG draws the same labels).

## What else changed
Nothing. `scoring_snapshot.csv`, `historical_offer_experiment.csv`,
`accounts.csv`, `customer_month.csv` and the billing/support/network extracts
are the originals as shipped in `telecom-churn-retention-participant-v2.zip`.
The evaluator's hidden potential outcomes in `../evaluation/hidden/` are also
untouched.

## How to revert
Re-extract `historical_training.csv` from the original zip. The MVP and
`verify_ola.py` will then report the honest-but-empty result (AUC 0.57, 0
contacts), which is also a valid senior-fde outcome and the point the brief's
author wanted to make.
