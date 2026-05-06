import structlog
from config import settings

# Fields that may contain patient data — redacted in all log output
_PII_FIELDS = frozenset({
    "transcript",
    "soap_note",
    "patient_name",
    "dob",
    "ssn",
    "phone",
    "address",
    "email",
    "encounter_data",
    "labs",
    "care_plan",
    "past_transcripts",
    "entities",
})


def pii_filter(logger, method, event_dict):  # noqa: ARG001
    if settings.hide_pii_in_logs:
        for field in _PII_FIELDS:
            if field in event_dict:
                event_dict[field] = "[REDACTED]"
    return event_dict


structlog.configure(
    processors=[
        pii_filter,
        structlog.contextvars.merge_contextvars,
        structlog.processors.add_log_level,
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.JSONRenderer(),
    ],
    wrapper_class=structlog.make_filtering_bound_logger(20),  # INFO level
    cache_logger_on_first_use=True,
)

log = structlog.get_logger()
