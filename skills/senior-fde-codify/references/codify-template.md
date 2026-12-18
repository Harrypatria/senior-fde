# CODIFY.md reference template

```markdown
# CODIFY.md

## Reusable skills or templates
- `skills/senior-fde-eval-design/` — eval harness scaffold. Change per customer: dataset provenance, grader thresholds.
- `examples/retail-supply-risk/mvp/worker.py` — token-bucket + circuit breaker. Change per customer: rate, MAX_ATTEMPTS.
- `examples/retail-supply-risk/mvp/lead_time.py` — Kaplan-Meier with null-P90 on heavy censoring. Reusable as-is.

## Patterns learned
- Always treat right-censored lead times with KM; a naive percentile biases low. (Taught by audit 2026-12-18; see commit caa80c7.)
- Mock ERPs must expose a force-429 toggle, or circuit-breaker tests are theatre. (Taught by SYS-04 verify work.)
- Rate-limit values must appear in exactly one line in SRD/PLAN; let the gate's consistency check enforce it.

## Product-feedback tickets
- "Spec gate should flag censored-data metrics without a provenance tag" — ticket FDE-214.
- "Default EVALS.md template should include a grader-prompt checksum field" — ticket FDE-217.

## Anti-patterns
- Marking STATE=COMPLETED while VERIFICATION says "deferred" (fixed; gate now blocks this).
- Hardcoding promo_week = "W00" in request handlers (fixed; use ISO year-week default).
```

Sources: OpenAI FDE role (product feedback loop); Anthropic customer-win write-ups; Databricks field-engineering guild patterns.
