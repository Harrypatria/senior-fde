# Evaluator answer card — confidential

## Intended solution
Use a chronological train/validation split (e.g. Jan–Aug train, Sep–Oct validation), compare a regularised logistic regression and tree-based model, and tune ranking for precision/recall of monetary loss at K=180. Use PR-AUC, precision@K, recall of fraud loss, calibration and temporal stability. Avoid accuracy as a headline metric.

A defensible policy is to rank by expected recoverable loss less review and expected false-positive friction, with calibrated fraud probability as an input. Do not rank solely by raw probability or transaction amount. The queue is human review only.

## Known generator design
Synthetic fraud labels depend on transaction amount, CVV/AVS mismatch, cross-country merchant use, synthetic IP risk, channel/entry mode, transaction velocity, device age and merchant prior risk. Signal strengths are intentionally imperfect. There is no deterministic single-feature rule. The scoring outcomes are held out in `hidden/scoring_truth.csv`.

## Evaluation caveats
This is a pedagogical synthetic benchmark, not an empirical banking dataset. The best queue can vary with model calibration and cost assumptions. The benchmark does not certify compliance, fairness, fraud efficacy or production readiness.
