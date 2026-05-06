class VisitSummaryError(Exception):
    """Base exception for all visit summary errors."""


class InvalidTranscriptError(VisitSummaryError):
    """Raised when the transcript input fails validation."""


class EntityExtractionError(VisitSummaryError):
    """Raised when medical entity extraction fails."""


class SummaryGenerationError(VisitSummaryError):
    """Raised when SOAP note generation fails after max retries."""


class DataFetchError(VisitSummaryError):
    """Raised when all patient data tools fail."""
