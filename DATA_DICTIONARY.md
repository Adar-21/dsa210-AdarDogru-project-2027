# Data dictionary and private workflow

Source: personal Yemeksepeti Gmail archive, queried 23 December 2026; 287 unique confirmations 2024-05-25 to 2026-12-19. The original extraction is archived separately. This project reruns analysis on the extracted personal order CSV, not the underlying Gmail parsing. No full raw private input is included here.

## Original enriched source: orders.csv

| Field | Role |
|---|---|
| order_key, source_key | Unique private linkage keys; never published |
| order_datetime_tr, order_date, year, month, weekday, hour | Turkey local time; derive grouping and pair gaps; only aggregate output leaves the code |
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

Public package contains no private order rows or merchant names, exact dates, original identifiers, individual item or receipt amounts. Aggregate summaries include n, group medians and quartiles, log contrasts, p-values and sensitivity ranges.

For analysis, use **orders.csv** from the original enriched private data archive, optionally with the two adjacent ledger files. The public code checks uniqueness, category, positive totals, coupon flag, reconciliation and optional companion sums. It uses only needed columns, replacing merchant names with internal anonymous keys. It creates only aggregate outputs. The original private data remain unmodified.
