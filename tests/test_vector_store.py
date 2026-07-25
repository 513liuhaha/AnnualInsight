import numpy as np

from src.indexing.vector_store import LocalVectorStore
from src.models import TextChunk


class FakeModel:
    def encode(self, texts, **kwargs):
        vectors = []
        for text in texts:
            vectors.append([1.0, 0.0] if "研发" in text else [0.0, 1.0])
        return np.asarray(vectors, dtype=np.float32)


def make_chunk(document_id: str, company: str, year: int, content: str) -> TextChunk:
    return TextChunk(
        page_content=content,
        metadata={
            "document_id": document_id,
            "file_name": f"{company}.pdf",
            "company_name": company,
            "stock_code": "000001",
            "report_year": year,
            "page_number": 1,
            "chunk_id": f"{document_id}_p1_c0",
        },
    )


def test_add_document_deduplicates_and_filters(tmp_path) -> None:
    store = LocalVectorStore(tmp_path, "fake")
    store._model = FakeModel()
    assert store.add_document([make_chunk("a", "甲公司", 2020, "研发投入")]) == "added"
    assert store.add_document([make_chunk("a", "甲公司", 2020, "研发投入")]) == "duplicate"
    assert store.add_document([make_chunk("b", "乙公司", 2021, "营业收入")]) == "added"

    assert len(store.list_documents()) == 2
    results = store.search("研发情况", companies={"甲公司"}, years={2020})
    assert len(results) == 1
    assert results[0].document_id == "a"
