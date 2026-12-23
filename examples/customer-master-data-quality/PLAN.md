# Atomic Wave Implementation Plan

## Wave 1: Deterministic Linkage Engine & Veto Gate
- **TASK-01 (SYS-01, SYS-02)**: Implement `mvp/linkage.py` with `normalize_name`, `trigram_jaccard`, `score_pair`, `apply_veto`. Pure stdlib. Produces PairDecision records with full feature vector and veto flags.
- **TASK-02 (SYS-03)**: Implement `mvp/uncertainty.py` with the mid-band router (`0.55 <= jaccard < 0.80` and no positive hard-identifier match -> HUMAN_REVIEW).

## Wave 2: Change-Request Pipeline & Sensitive-Field Policy
- **TASK-03 (SYS-04, SYS-05)**: Implement `mvp/changes.py` with field-source rule lookup, evidence classifier, rationale builder, sensitive-field approval gate.

## Wave 3: Persistence, Audit, DQ Visibility
- **TASK-04 (SYS-06, SYS-07)**: Implement `mvp/db.py` (SQLite seed from `data/*.csv`, tables: source_record, candidate_pair, change_request, pair_decision, change_decision, approval, audit_log). Implement `/api/v1/dq-visibility` aggregator.

## Wave 4: FastAPI Surface & Dashboard
- **TASK-05 (SYS-01..SYS-07)**: Implement `mvp/main.py` exposing linkage/run, changes/run, pairs, changes, approvals, approve, dq-visibility, verification, verification/write. Static dashboard at `mvp/static/index.html`.

## Wave 5: Verification Harness
- **TASK-06 (SYS-08)**: Implement `scripts/verify_quality.py` (TestClient-based). Reads `evaluation/*.csv` gold labels, runs linkage + changes, scores all eight OLAs, writes `VERIFICATION.md` with eight `[PASS]` rows.
