# Qwen technical acceptance

Accepted for the frozen common-complete analysis. The formal run ended at 2026-12-04T23:53:14+08:00. All 43,200 planned logical slots were issued exactly once, with 43,199 HTTP 200 responses and 43,199 strict valid votes. The 240 development calls all passed. The common-complete panel contains 1,799 of 1,800 cases and meets the 1,710-case threshold.

| Formal endpoint | Count |
| --- | ---: |
| Read timeouts | 1 |
| Other invalid responses | 0 |
| Truncated outputs | 0 |
| Retries | 0 |
| Input tokens | 9,681,495 |
| Output tokens | 215,995 |
| Thinking tokens | 0 |
| Reported cached input tokens | 0 |
| Median / p95 transport latency (seconds) | 0.935 / 1.156 |

Formal usage-rated cost was CNY 8.1771860 with CNY 0.0019656 reserved for timeouts. Development plus formal committed total was CNY 8.2246076. The ledger remained below the CNY 15 cap. Cost uses the locked tariff and error reservations. Provider invoice and timeout charges were unavailable.

All received formal responses reported qwen-plus-2025-12-01 via the mainland endpoint. Formal fingerprint values were ['None']. The request used temperatures 0 and 0.7, JSON object mode, and disabled thinking and search. Queue, prompt bytes, case labels and relations, replayed strict parser votes and frozen analysis digests matched. The prior pause and resumed timeout treatment are documented in the original run record. All missing slots are retained in the vote export.

The raw responses stay in the original restricted archive. Its SHA-256 is 3e592b573784e5a4229f43f04be3b552dde7102a77c18e088135d5acbd2c5ae7.
