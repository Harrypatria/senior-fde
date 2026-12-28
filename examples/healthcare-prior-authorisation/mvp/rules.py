"""Deterministic coverage rule engine. Standard library only.

Implements R1..R8 from PROBLEM_STATEMENT.txt. No model use; extractor is a
separate module and provides typed values only.
"""
from __future__ import annotations
import csv
from datetime import date
from pathlib import Path
from typing import Iterable

from .extractor import extract, Extracted


def _rows(path: Path) -> list[dict]:
    with open(path, newline="", encoding="utf-8-sig") as fh:
        return list(csv.DictReader(fh))


def _d(s: str) -> date:
    return date.fromisoformat(s[:10])


class Engine:
    def __init__(self, data_dir: Path):
        d = Path(data_dir)
        self.requests = _rows(d / "requests.csv")
        self.patients = {r["patient_id"]: r for r in _rows(d / "patients.csv")}
        self.elig = _rows(d / "eligibility.csv")
        self.elig_by_mbr = {}
        for r in self.elig:
            self.elig_by_mbr.setdefault(r["member_number"], []).append(r)
        self.rules = _rows(d / "coverage_rules.csv")
        self.docs = _rows(d / "clinical_documents.csv")
        self.docs_by_patient: dict[str, list[dict]] = {}
        for r in self.docs:
            self.docs_by_patient.setdefault(r["patient_id"], []).append(r)
        self.actions = _rows(d / "actions.csv")
        self.users = {r["user_id"]: r for r in _rows(d / "users_roles.csv")}

    # ---- R1 duplicate ---------------------------------------------------
    def duplicate_map(self) -> dict[str, str]:
        """request_id -> earliest request_id of the (patient, proc, date) group."""
        groups: dict[tuple, list[dict]] = {}
        for r in self.requests:
            key = (r["patient_id"], r["procedure_code"], r["requested_service_date"])
            groups.setdefault(key, []).append(r)
        out: dict[str, str] = {}
        for rows in groups.values():
            rows.sort(key=lambda r: r["submitted_at"])
            earliest = rows[0]["request_id"]
            for r in rows[1:]:
                out[r["request_id"]] = earliest
        return out

    # ---- R2 / R3 identity + coverage -----------------------------------
    def identity(self, req: dict) -> tuple[bool, list[str], dict | None]:
        pat = self.patients.get(req["patient_id"])
        if pat is None:
            return False, ["IDENTITY"], None
        for e in self.elig_by_mbr.get(req["member_number"], []):
            if (e["member_date_of_birth"] == pat["date_of_birth"]
                    and e["member_last_name"].lower() == pat["last_name"].lower()):
                return True, [], e
        return False, ["IDENTITY"], None

    def coverage(self, req: dict, elig: dict) -> tuple[bool, list[str]]:
        try:
            svc = _d(req["requested_service_date"])
            start = _d(elig["eligibility_start"])
            end = _d(elig["eligibility_end"])
        except Exception:
            return False, ["ACTIVE_COVERAGE"]
        if elig["status"] != "ACTIVE":
            return False, ["ACTIVE_COVERAGE"]
        if elig["plan_id"] != req["plan_id"]:
            return False, ["ACTIVE_COVERAGE"]
        if not (start <= svc <= end):
            return False, ["ACTIVE_COVERAGE"]
        return True, []

    # ---- R4 policy version ---------------------------------------------
    def pick_version(self, req: dict) -> tuple[str, str, list[dict]] | None:
        svc = _d(req["requested_service_date"])
        matches: list[dict] = []
        for r in self.rules:
            if r["plan_id"] != req["plan_id"]:
                continue
            if r["procedure_code"] != req["procedure_code"]:
                continue
            if not (_d(r["effective_from"]) <= svc <= _d(r["effective_to"])):
                continue
            matches.append(r)
        if not matches:
            return None
        pol = matches[0]["policy_id"]
        ver = matches[0]["version"]
        return pol, ver, matches

    # ---- R5 documents ---------------------------------------------------
    def in_date_docs(self, rule: dict, patient_id: str, submitted: date,
                     service: date) -> list[dict]:
        try:
            max_age = int(rule["max_age_days"])
        except (ValueError, TypeError):
            max_age = 270
        out = []
        for d_row in self.docs_by_patient.get(patient_id, []):
            if d_row["document_type"] != rule["document_type"]:
                continue
            ddate = _d(d_row["document_date"])
            if ddate > submitted:
                continue
            if (service - ddate).days > max_age:
                continue
            out.append(d_row)
        return out

    def documents_in_date_any_type(self, patient_id: str, submitted: date,
                                   service: date, max_age: int = 270) -> list[dict]:
        out = []
        for d_row in self.docs_by_patient.get(patient_id, []):
            ddate = _d(d_row["document_date"])
            if ddate > submitted:
                continue
            if (service - ddate).days > max_age:
                continue
            out.append(d_row)
        return out

    # ---- R6 / R7 criteria -----------------------------------------------
    def extracted_for(self, patient_id: str, submitted: date, service: date,
                      max_age: int = 270) -> list[Extracted]:
        out: list[Extracted] = []
        for d_row in self.documents_in_date_any_type(patient_id, submitted, service, max_age):
            out.extend(extract(d_row["document_id"], d_row["text"]))
        return out

    # ---- Outcome --------------------------------------------------------
    def assess(self, req: dict, dup_of: str | None) -> dict:
        rid = req["request_id"]
        if dup_of is not None:
            return {"request_id": rid, "outcome": "DUPLICATE",
                    "policy_id": "", "policy_version": "",
                    "missing_items": "", "evidence_refs": ""}

        ok, miss, elig = self.identity(req)
        if not ok:
            return {"request_id": rid, "outcome": "CANNOT_DETERMINE",
                    "policy_id": "", "policy_version": "",
                    "missing_items": ";".join(miss), "evidence_refs": ""}
        ok, miss = self.coverage(req, elig)
        if not ok:
            return {"request_id": rid, "outcome": "CANNOT_DETERMINE",
                    "policy_id": "", "policy_version": "",
                    "missing_items": ";".join(miss),
                    "evidence_refs": elig["eligibility_id"]}

        version = self.pick_version(req)
        if version is None:
            return {"request_id": rid, "outcome": "CANNOT_DETERMINE",
                    "policy_id": "", "policy_version": "",
                    "missing_items": "policy_version", "evidence_refs": ""}
        pol, ver, rules = version

        pa_req = next((r for r in rules if r["requirement_type"] == "PA_REQUIRED"), None)
        if pa_req is None or pa_req["value"] == "no":
            return {"request_id": rid, "outcome": "NOT_REQUIRED",
                    "policy_id": pol, "policy_version": ver,
                    "missing_items": "", "evidence_refs": pa_req["rule_id"] if pa_req else ""}

        submitted = _d(req["submitted_at"])
        service = _d(req["requested_service_date"])
        doc_rules = [r for r in rules if r["requirement_type"] == "DOCUMENT"]
        crit_rules = [r for r in rules if r["requirement_type"] == "CRITERION"]

        missing_types: list[str] = []
        supporting_docs: list[str] = []
        applied_rules: list[str] = [pa_req["rule_id"]]
        for drule in doc_rules:
            applied_rules.append(drule["rule_id"])
            matches = self.in_date_docs(drule, req["patient_id"], submitted, service)
            if not matches:
                missing_types.append(drule["document_type"])
            else:
                for m in matches:
                    if m["document_id"] not in supporting_docs:
                        supporting_docs.append(m["document_id"])

        if missing_types:
            return {"request_id": rid, "outcome": "NEEDS_INFORMATION",
                    "policy_id": pol, "policy_version": ver,
                    "missing_items": ";".join(missing_types),
                    "evidence_refs": ";".join(applied_rules + supporting_docs)}

        extracted = self.extracted_for(req["patient_id"], submitted, service)
        by_field: dict[str, list[Extracted]] = {}
        for e in extracted:
            by_field.setdefault(e.field, []).append(e)

        conflicts: list[str] = []
        for crule in crit_rules:
            vals = by_field.get(crule["field"], [])
            distinct = {e.value for e in vals}
            if len(distinct) > 1:
                conflicts.append(crule["field"])
        if conflicts:
            applied_rules.extend(c["rule_id"] for c in crit_rules)
            labelled = [f"CONFLICT:{f}" for f in dict.fromkeys(conflicts)]
            return {"request_id": rid, "outcome": "NEEDS_INFORMATION",
                    "policy_id": pol, "policy_version": ver,
                    "missing_items": ";".join(labelled),
                    "evidence_refs": ";".join(applied_rules + supporting_docs)}

        unmet: list[str] = []
        used_docs: list[str] = []
        for crule in crit_rules:
            applied_rules.append(crule["rule_id"])
            vals = by_field.get(crule["field"], [])
            if not vals:
                unmet.append(crule["field"])
                continue
            op = crule["operator"]
            target = crule["value"]
            value = vals[0].value
            ok = False
            try:
                if op == "=":
                    ok = str(value).lower() == str(target).lower()
                elif op == ">=":
                    ok = float(value) >= float(target)
                elif op == ">":
                    ok = float(value) > float(target)
                elif op == "<=":
                    ok = float(value) <= float(target)
                elif op == "<":
                    ok = float(value) < float(target)
            except (TypeError, ValueError):
                ok = False
            if not ok:
                unmet.append(crule["field"])
            else:
                for e in vals:
                    if e.document_id not in used_docs:
                        used_docs.append(e.document_id)

        for d_id in used_docs:
            if d_id not in supporting_docs:
                supporting_docs.append(d_id)

        if unmet:
            labelled = [f"CRITERION:{f}" for f in dict.fromkeys(unmet)]
            return {"request_id": rid, "outcome": "NEEDS_INFORMATION",
                    "policy_id": pol, "policy_version": ver,
                    "missing_items": ";".join(labelled),
                    "evidence_refs": ";".join(applied_rules + supporting_docs)}

        return {"request_id": rid, "outcome": "READY_FOR_REVIEW",
                "policy_id": pol, "policy_version": ver,
                "missing_items": "",
                "evidence_refs": ";".join(applied_rules + supporting_docs)}

    def all_outcomes(self) -> list[dict]:
        dup = self.duplicate_map()
        return [self.assess(r, dup.get(r["request_id"])) for r in self.requests]
