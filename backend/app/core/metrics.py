"""Application-level Prometheus metrics for Enterprise Phase 10 Monitoring (Group B4)."""

from prometheus_client import Counter, Gauge

DEPENDENCY_UP = Gauge(
    "careeros_dependency_up",
    "Health status of core CareerOS dependencies (1=up, 0=down)",
    ["dependency"],
)

PAYMENT_MISMATCH_TOTAL = Counter(
    "careeros_payment_reconciliation_mismatch_total",
    "Total Vietcombank payment reconciliation mismatches detected",
    ["gateway"],
)

TRANSLATION_JOB_FAILED_TOTAL = Counter(
    "careeros_translation_jobs_failed_total",
    "Total failed or validation-rejected bilingual translation jobs",
    ["error_code"],
)

AI_GATEWAY_FAILURE_TOTAL = Counter(
    "careeros_ai_gateway_failures_total",
    "Total AI Gateway provider failures or timeouts",
    ["provider"],
)
