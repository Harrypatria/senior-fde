# Source notes and data-quality traps

1. **Usage unit change:** usage is in GB for Jan–Jun 2025 and MB for Jul–Dec 2025. Convert MB to GB (divide by 1024) and check the distribution after conversion.
2. **Temporal leakage:** `accounts.csv` contains `post_decision_disconnect_request`, `post_decision_disconnect_request_date` and `final_account_status`, which are populated from the hidden February 2026 no-offer outcome. These fields are not available at the 31 Jan scoring cutoff.
3. **Historical churn target:** `historical_training.csv` contains synthetic `churn_next_30d` labels for Jan–Nov snapshots. It is separate from the experiment table and should be used for baseline churn prediction.
4. **Randomized offer experiment:** `historical_offer_experiment.csv` contains a 50/50 randomized offer/control assignment among customers who passed the fictional marketing eligibility safeguards at the historical snapshot. It now includes `observed_churn_next_30d`, the synthetic outcome after the assigned arm. Offers are distributed across O10/O15/O25. `service_type_segment` is descriptive only; assignment was not stratified by it. The same customer can appear in more than one month; account for repeated observations.
5. **No experimental policy violations:** the historical experiment excludes no-consent, vulnerable and open-complaint customer-months. It is not evidence for treatment effects in excluded groups.
6. **Network-led churn:** high outage burden is not a discount problem. The answer card specifies a network remediation threshold.
7. **Contact harm:** the future evaluator truth includes a small segment for whom contact increases churn probability. Do not assume all offer effects are positive.
8. **Source reconciliation:** billing, support and network source extracts are aligned to the integrated monthly snapshot. Reconcile by customer and month; do not silently aggregate duplicate keys.
9. **Safeguards:** consent, vulnerability and open complaint flags are fictional operational policy fields, not legal claims about a named country.
10. **Replay:** use a deterministic key such as `2026-02:<customer_id>:retention-v1`. Re-running the same scoring period must not create duplicate contacts.
