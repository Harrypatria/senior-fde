"""SYS-06 reason codes from transaction evidence."""
from __future__ import annotations
import pandas as pd


def reason_codes(row: pd.Series) -> str:
    codes = []
    if int(row.get("country_mismatch", 0)) == 1:
        codes.append("country_mismatch")
    if str(row.get("cvv_result", "match")) != "match":
        codes.append("cvv_fail")
    if str(row.get("avs_result", "match")) != "match":
        codes.append("avs_fail")
    if float(row.get("ip_risk_score", 0.0)) >= 0.7:
        codes.append("ip_risk_high")
    if int(row.get("transactions_1h", 0)) >= 3 or int(row.get("transactions_24h", 0)) >= 8:
        codes.append("velocity_high")
    if int(row.get("device_age_days", 999)) <= 30:
        codes.append("device_new")
    if float(row.get("merchant_baseline_risk", 0.0)) >= 0.15:
        codes.append("merchant_high_risk")
    if float(row.get("amount", 0.0)) >= 1000.0:
        codes.append("amount_high")
    if not codes:
        codes.append("model_score_high")
    return "|".join(codes)
