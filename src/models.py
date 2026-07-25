from dataclasses import asdict, dataclass
from typing import Any


@dataclass(slots=True)
class PageDocument:
    page_content: str
    metadata: dict[str, Any]


@dataclass(slots=True)
class TextChunk:
    page_content: str
    metadata: dict[str, Any]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(slots=True)
class RetrievedChunk:
    content: str
    score: float
    file_name: str
    page_number: int
    chunk_id: str
    document_id: str
    company_name: str | None = None
    stock_code: str | None = None
    report_year: int | None = None


@dataclass(slots=True)
class IndexingResult:
    document_id: str
    file_name: str
    pages: int
    chunks: int
    saved_path: str
    status: str
    company_name: str | None
    stock_code: str | None
    report_year: int | None


@dataclass(slots=True)
class AnswerPoint:
    text: str
    source_number: int
    page_number: int


@dataclass(slots=True)
class ConciseAnswer:
    lead: str
    points: list[AnswerPoint]
    warning: str | None = None
