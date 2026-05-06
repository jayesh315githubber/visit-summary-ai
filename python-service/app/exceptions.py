class VisitSummaryError(Exception):
    """Base exception."""

class InvalidTranscriptError(VisitSummaryError):
    """Empty or too-long transcript."""

class EntityExtractionError(VisitSummaryError):
    """Medical entity extraction failed."""

class SummaryGenerationError(VisitSummaryError):
    """SOAP note generation failed after max retries."""

class DataFetchError(VisitSummaryError):
    """All patient data tools failed."""
