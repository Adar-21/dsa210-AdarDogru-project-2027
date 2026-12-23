# Data dictionary and private workflow

Source: personal Yemeksepeti Gmail archive, queried 23 December 2026; 287 unique confirmations 2024-05-25 to 2026-12-19. The original extraction is archived separately. This project reruns analysis on the extracted personal order CSV, not the underlying Gmail parsing. No full raw private input is included here.

## Original enriched source: orders.csv

| Field | Role |
|---|---|
| order_key, source_key | Unique private linkage keys; never published |
| order_datetime_tr, order_date, year, month, weekday, hour | Turkey local time; derive grouping and pair gaps; exact dates and time are withheld; public data retain month/year and ranked gap windows |
| merchant, category | Seller grouping (internal pseudonym) and restaurant/market filter |
| payment_method | Not used; do not publish |
| priced_item_subtotal_try | Listed priced product lines; may include item-specific reductions |
| coupon_line_present, coupon_discount_try | Explicit coupon flag and positive redemption amount (0 means no coupon line, not necessarily unavailable) |
| other_discount_try | Positive separate noncoupon order discount |
| delivery_fee_line_try, platform_fee_line_try, bag_fee_line_try, door_payment_fee_line_try | Separately displayed identified fee amounts; unmatched fees may not be zero |
| extracted_components_total_try | Sum of extracted ledger components |
| confirmed_order_total_try | Quoted order total, not settled payment |
| reconciliation_gap_try, reconciles | Quoted total less extracted ledger sum; tolerance 0.02 TRY |
| priced_item_rows, unpriced_item_candidate_count | Priced receipt lines and unpriced item candidates; not exact items purchased |
| cancel_candidate_count, status | Imperfect cancellation linkage and confirmation status; no certainty of delivery |

Derived: coupon vs no coupon; coupon-only, mixed, other-only, neither; log of positive gross and net; internal seller-period keys; potential cancellation excludes from primary.

## Other private files

| File | Rows | Role |
|---|---:|---|
| priced_items_PRIVATE.csv | 1,056 | Order-level subtotal validation; product details not published |
| receipt_ledger_PRIVATE.csv | 1,549 | Extracted component sum validation |
| invoices.csv | 135 | 47 exactly linked; not added to purchase totals |
| refund_cancellation_events.csv | 18 | 14 refund unmatched, four cancellation candidates |
| promotion_message_candidates.csv | 377 | Not necessarily individual offers or actual availability |
| PRIVATE_source_mapping/ | 4 CSV tables | Original receipt IDs and email source identifiers; private |
| extraction_summary.json | 1 summary | Coverage and extraction quality |

## Public replication inputs (version 3)

| File / field | Meaning |
|---|---|
| data/restaurant_orders.csv | 240 genuine restaurant observations; 236 eligible after cancellation flags |
| row_key | New sequential analysis identifier, not a transaction or email ID |
| seller_group | Stable pseudonymous seller grouping; no real names or mapping |
| year, month | Calendar group (not date or time of day) |
| basket_try, checkout_try | Exact listed subtotal and quoted checkout monetary amounts required to reproduce reported medians and log outcomes |
| coupon_try, other_discount_try | Separately displayed monetary discounts; zero means no separately displayed line |
| priced_lines | Count of priced receipt lines |
| possible_cancelled, reconciled | Binary extraction audit flags |
| data/nearest_pair_candidates.csv | 232 unordered eligible same-seller exposure-discordant pairs that fall within 60 days under at least one exposure definition |
| row_a, row_b | Links to analysis row keys only |
| gap_rank | Equal original distances have equal ordinal ranks; order is preserved, exact distances omitted |
| minimum_window_days | First qualifying threshold in 7/14/30/60 days |
| data/source_manifest.json | 47 excluded market orders aggregated by exposure subtype and historical private-source companion audit |

The restaurant rows contain pseudonymized personal monetary measurements, not direct identifiers. No original receipt or email ID, merchant name, exact date/time, product text, payment method or market-level transaction value is published. The market aggregate and companion-audit counts are derived from the private source; raw extraction and companion ledgers cannot be independently re-extracted from this release. The full numerical analyses and figures can be reproduced using the public files alone.

Run `python3 src/coupon_analysis.py` for public replication; the optional `--input` path reruns the private source and companion verification. `src/public_data.py --private-input /path/to/orders.csv` is the deterministic minimization workflow (owner-only private input). The original private data remain unmodified.
