# EVALS.md reference template

Provenance tags on every row: `[Company-stated]` (sourced from the company's own public writing), `[Practitioner]` (first-hand FDE experience), `[Our design]` (synthesised here).

## Template

```markdown
# EVALS.md

## REQ-02: Supplier lead-time P50/P90 within ±10% of held-out truth
- Dataset: 120 historical POs, 70/30 train/holdout, 18% censored. [Customer-sourced]
- Grader: numeric tolerance; |pred_p50 - true_p50| / true_p50 <= 0.10 on >= 90% of lanes. [Our design]
- Failure modes: naive mean on censored data (silently biases low); null P90 reported as 0. [Practitioner]
- Pass threshold: 90% of lanes within tolerance AND zero silent-null reports.

## REQ-05: Risk decision explanation is faithful to inputs
- Dataset: 40 adversarial prompts where DOS and cover disagree. [Our design]
- Grader: LLM-as-judge with locked rubric prompt (hash: 8b4c…). [Company-stated: Anthropic evals pattern]
- Pass threshold: judge score >= 4.2/5 mean, zero scores < 3.0.
```

## Grader-type cheatsheet

| Grader              | Use when                              | Pass criterion shape      |
|---------------------|---------------------------------------|---------------------------|
| exact match         | deterministic classification          | accuracy >= X             |
| numeric tolerance   | regression, lead-time, forecast       | abs_err <= X on >= Y%     |
| LLM-as-judge        | free-text decisions, explanations     | locked prompt, score >= X |
| human review        | high-stakes, small N                  | reviewer agreement >= X   |

Sources: Anthropic "Building effective agents"; OpenAI FDE role description; FDE Academy playbook (eval-first).
