# Replication data (personal-data project)

These are minimized analysis inputs from the student's own order confirmations, not fabricated data.

- `restaurant_orders.csv`: 240 pseudonymized restaurant observations, including four possible cancellations.
- `nearest_pair_candidates.csv`: 232 candidate pairs; only ordinal gap rank and qualifying time window, no exact date or time.
- `source_manifest.json`: aggregated excluded-market information and historical private source audit.

From the repository root run `python3 src/coupon_analysis.py` to recompute the entire numerical summary, then `python3 src/figures.py` to reproduce the charts. The notebook also calculates results from these files by default. `python3 -m unittest discover -s tests -v` checks the recomputation against the published summary.

Original receipts, merchant names, product text, full dates/times, payment methods and email identifiers are deliberately withheld. Exact amounts and calendar year/month are necessary for the published analysis and are personally derived measurements, not anonymous population observations. Historical extraction and private ledger checks remain source-level audit records; the public statistical calculation does not rely on access to the original receipts. See the [data dictionary](../DATA_DICTIONARY.md).
