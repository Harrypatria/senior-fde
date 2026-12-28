"""Regex-only clinical text extractor. No network, no model, no API key.

Returns typed criterion values the deterministic rule engine consumes.
Confidence is informational; the rule engine ignores it.
"""
from __future__ import annotations
import re
from dataclasses import dataclass


@dataclass(frozen=True)
class Extracted:
    field: str
    value: object
    document_id: str
    confidence: float
    pattern_hit: str


_WEEKS_PATTERNS = [
    re.compile(r"[Cc]onservative therapy duration[: ]+(\d+)\s*weeks?"),
    re.compile(r"[Hh]as undertaken conservative therapy for (\d+)\s*weeks?"),
    re.compile(r"[Cc]ompleted (\d+)\s*weeks? of conservative therapy"),
    re.compile(r"conservative therapy for (\d+)\s*weeks?"),
    re.compile(r"(\d+)\s*weeks? of conservative therapy"),
]
_MONTHS_PATTERNS = [
    re.compile(r"symptoms? over the past (\d+)\s*months?"),
    re.compile(r"[Ss]ymptom duration[: ]+(\d+)\s*months?"),
    re.compile(r"[Ss]ymptoms? present for (\d+)\s*months?"),
    re.compile(r"symptoms? for (\d+)\s*months?"),
    re.compile(r"(\d+)\s*months? of symptoms"),
]
_BMI_PATTERNS = [
    re.compile(r"BMI measured at (\d+(?:\.\d+)?)"),
    re.compile(r"BMI\s*[=:]\s*(\d+(?:\.\d+)?)"),
    re.compile(r"BMI of (\d+(?:\.\d+)?)"),
    re.compile(r"BMI\s+(\d+(?:\.\d+)?)"),
    re.compile(r"[Bb]ody mass index recorded as (\d+(?:\.\d+)?)"),
]
_IMAGING_PATTERNS = [
    (re.compile(r"[Ii]maging confirms the structural finding"), "yes"),
    (re.compile(r"[Ii]maging finding confirmed"), "yes"),
    (re.compile(r"[Ff]indings consistent with"), "yes"),
    (re.compile(r"confirmed on imaging"), "yes"),
    (re.compile(r"[Nn]o imaging finding"), "no"),
]


def extract(document_id: str, text: str) -> list[Extracted]:
    out: list[Extracted] = []
    if not text:
        return out
    for pat in _WEEKS_PATTERNS:
        m = pat.search(text)
        if m:
            out.append(Extracted("conservative_therapy_weeks", int(m.group(1)),
                                 document_id, 0.95, pat.pattern))
            break
    for pat in _MONTHS_PATTERNS:
        m = pat.search(text)
        if m:
            out.append(Extracted("symptom_duration_months", int(m.group(1)),
                                 document_id, 0.95, pat.pattern))
            break
    for pat in _BMI_PATTERNS:
        m = pat.search(text)
        if m:
            out.append(Extracted("bmi", float(m.group(1)),
                                 document_id, 0.95, pat.pattern))
            break
    for pat, val in _IMAGING_PATTERNS:
        if pat.search(text):
            out.append(Extracted("imaging_finding_confirmed", val,
                                 document_id, 0.9, pat.pattern))
            break
    return out
