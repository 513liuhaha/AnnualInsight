class AnnualInsightError(Exception):
    """Base application error."""


class PDFExtractionError(AnnualInsightError):
    """Raised when PDF text cannot be extracted."""


class VectorStoreError(AnnualInsightError):
    """Raised when a local vector index operation fails."""
