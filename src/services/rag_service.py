from src.config import Settings
from src.generation.concise_answer import build_concise_answer
from src.indexing.text_splitter import split_pages
from src.indexing.vector_store import LocalVectorStore
from src.ingestion.metadata_extractor import extract_report_metadata
from src.ingestion.pdf_loader import (
    load_pdf_pages,
    save_uploaded_pdf,
    validate_pdf,
)
from src.models import ConciseAnswer, IndexingResult, RetrievedChunk


class RagService:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.store = LocalVectorStore(settings.vector_store_dir, settings.embedding_model)

    def index_bytes(self, file_name: str, content: bytes) -> IndexingResult:
        validate_pdf(file_name, content, self.settings.max_upload_mb)
        document_id, path = save_uploaded_pdf(file_name, content, self.settings.upload_dir)
        pages = load_pdf_pages(path, file_name=file_name, document_id=document_id)
        metadata = extract_report_metadata(
            file_name, "\n".join(page.page_content for page in pages[:5])
        )
        for page in pages:
            page.metadata.update(metadata)
        chunks = split_pages(
            pages,
            chunk_size=self.settings.chunk_size,
            chunk_overlap=self.settings.chunk_overlap,
        )
        status = self.store.add_document(chunks)
        return IndexingResult(
            document_id=document_id,
            file_name=file_name,
            pages=len(pages),
            chunks=len(chunks),
            saved_path=str(path),
            status=status,
            company_name=metadata["company_name"],
            stock_code=metadata["stock_code"],
            report_year=metadata["report_year"],
        )

    def list_documents(self) -> list[dict]:
        return self.store.list_documents()

    def search(
        self,
        question: str,
        top_k: int | None = None,
        *,
        document_ids: set[str] | None = None,
        companies: set[str] | None = None,
        years: set[int] | None = None,
    ) -> list[RetrievedChunk]:
        question = question.strip()
        if not question:
            raise ValueError("问题不能为空")
        return self.store.search(
            question,
            top_k or self.settings.top_k,
            document_ids=document_ids,
            companies=companies,
            years=years,
        )

    def answer(
        self,
        question: str,
        top_k: int | None = None,
        *,
        document_ids: set[str] | None = None,
        companies: set[str] | None = None,
        years: set[int] | None = None,
    ) -> tuple[ConciseAnswer, list[RetrievedChunk]]:
        sources = self.search(
            question,
            top_k,
            document_ids=document_ids,
            companies=companies,
            years=years,
        )
        return build_concise_answer(question, sources), sources
