# Evaluator files

Keep out of both builds. `python3 evaluation/score.py --data data --out <folder>` scores OLA-1 to OLA-7. OLA-8 is judged by reading the folder. `holdout/` holds a second set of 40 cases with note wording the builders never saw; run each solution on `holdout/data` unchanged and score with `--expected evaluation/holdout`. Evaluator IDs are never inputs to a solution.
