# MVP Verification & Eval Report — Customer & Master Data Quality

- **Generated**: 2026-12-28T13:09:56+00:00
- **Harness**: `scripts/verify_quality.py` (reads evaluation/*.csv for scoring only)

## OLA Scorecard

| OLA | REQ | Target | Observed | Status |
|-----|-----|--------|----------|--------|
| OLA-01 | REQ-01, REQ-02 | precision >= 0.95 on labeled AUTO_MERGE | precision=1.0 tp=129/auto=129 recall=0.9627 | [PASS] |
| OLA-02 | REQ-02 | zero holdout false merges | holdout_different=6 false_merges=0 | [PASS] |
| OLA-03 | REQ-03 | uncertain -> HUMAN_REVIEW | mis_routed=0 | [PASS] |
| OLA-04 | REQ-04 | change evidence completeness | total=60 missing=0 | [PASS] |
| OLA-05 | REQ-05 | sensitive-field approval | sensitive=30 held=30 | [PASS] |
| OLA-06 | REQ-06 | audit completeness | pairs=160 changes=60 uncovered=0 | [PASS] |
| OLA-07 | REQ-07 | DQ visibility | sources=4 | [PASS] |
| OLA-08 | REQ-08 | written trail | missing=0 | [PASS] |

## Raw payload

```json
{
  "ola_1_precision": {
    "target": "precision >= 0.95 on labeled AUTO_MERGE",
    "auto_merge_count": 129,
    "true_positives": 129,
    "precision": 1.0,
    "recall_reported": 0.9627,
    "pass": true
  },
  "ola_2_holdout_false_merges": {
    "target": "zero holdout false merges",
    "holdout_different_entity_pairs": 6,
    "false_merges": [],
    "pass": true
  },
  "ola_3_uncertain_routing": {
    "target": "100% of uncertain pairs routed to HUMAN_REVIEW",
    "mis_routed_uncertain_pairs": [],
    "pass": true
  },
  "ola_4_change_evidence": {
    "target": "100% of change decisions carry current + proposed + source + evidence + rationale",
    "total": 60,
    "missing_any_field": [],
    "pass": true
  },
  "ola_5_sensitive_approval": {
    "target": "100% of sensitive-field change requests held for approval",
    "sensitive_requests": 30,
    "held_for_approval": 30,
    "pass": true
  },
  "ola_6_audit_completeness": {
    "target": "every pair and change has an audit row",
    "pairs_covered": 160,
    "changes_covered": 60,
    "uncovered": [],
    "pass": true
  },
  "ola_7_dq_visibility": {
    "target": "missing + conflict counts published per source x field",
    "report": {
      "BILLING": {
        "tax_identifier": {
          "missing_count": 19,
          "conflict_count": 0,
          "total": 61
        },
        "website_domain": {
          "missing_count": 13,
          "conflict_count": 0,
          "total": 61
        },
        "country": {
          "missing_count": 0,
          "conflict_count": 1,
          "total": 61
        },
        "postcode": {
          "missing_count": 5,
          "conflict_count": 1,
          "total": 61
        }
      },
      "CRM": {
        "tax_identifier": {
          "missing_count": 30,
          "conflict_count": 0,
          "total": 90
        },
        "website_domain": {
          "missing_count": 15,
          "conflict_count": 0,
          "total": 90
        },
        "country": {
          "missing_count": 0,
          "conflict_count": 1,
          "total": 90
        },
        "postcode": {
          "missing_count": 20,
          "conflict_count": 1,
          "total": 90
        }
      },
      "CS_SPREADSHEET": {
        "tax_identifier": {
          "missing_count": 18,
          "conflict_count": 0,
          "total": 49
        },
        "website_domain": {
          "missing_count": 14,
          "conflict_count": 0,
          "total": 49
        },
        "country": {
          "missing_count": 0,
          "conflict_count": 0,
          "total": 49
        },
        "postcode": {
          "missing_count": 13,
          "conflict_count": 0,
          "total": 49
        }
      },
      "SUPPORT": {
        "tax_identifier": {
          "missing_count": 21,
          "conflict_count": 0,
          "total": 58
        },
        "website_domain": {
          "missing_count": 15,
          "conflict_count": 0,
          "total": 58
        },
        "country": {
          "missing_count": 0,
          "conflict_count": 0,
          "total": 58
        },
        "postcode": {
          "missing_count": 14,
          "conflict_count": 0,
          "total": 58
        }
      }
    },
    "pass": true
  },
  "ola_8_written_trail": {
    "target": "written trail present (spec gate checked externally)",
    "missing_artefacts": [],
    "pass": true
  }
}
```
