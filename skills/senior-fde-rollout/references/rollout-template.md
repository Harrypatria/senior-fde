# ROLLOUT.md reference template

```markdown
# ROLLOUT.md

## Traffic ramp
| Stage   | Share | Hold time | Gate (must hold for duration)                        |
|---------|-------|-----------|------------------------------------------------------|
| Canary  | 1%    | 2h        | p95 < 400ms AND error_rate < 0.5% AND breaker=CLOSED |
| Beta    | 10%   | 24h       | + decision-override rate < 2%                        |
| Scale   | 50%   | 48h       | + queue depth < 20 sustained                         |
| Full    | 100%  | n/a       | all above                                            |

## Dashboards (Grafana)
- Request rate and p95 latency: /d/retail-risk-api
- Decision mix (HEALTHY/TRANSFER/BLOCK): /d/retail-risk-decisions
- Worker depth and breaker state: /d/retail-risk-worker
- Mock-ERP 429 rate: /d/retail-risk-erp

## On-call rotation
- Weeks 1-4: @name-1 primary, @name-2 secondary. Pager threshold: breaker=OPEN > 2 min OR p95 > 800ms for 5 min.
- Steady state: platform on-call rotation; escalate to FDE lead within 15 min.

## Incident response
- Rollback: `kubectl set image deploy/retail-risk api=ghcr.io/acme/retail-risk:v1.0.0`
- Kill switch feature flag: `retail_risk_decision_enabled=false`
- Measured rollback time (staging dry-run, 2026-12-17): 2m 48s. [PASS]
- Post-incident template: see docs/runbooks/postmortem.md
```

Sources: OpenAI FDE role on production ownership; Anthropic customer deployment write-ups; FDE Academy rollout playbook; PagerDuty incident-response templates.
