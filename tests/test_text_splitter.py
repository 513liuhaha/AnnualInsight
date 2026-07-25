from src.indexing.text_splitter import split_pages
from src.models import PageDocument


def test_splitter_keeps_page_metadata_and_unique_ids() -> None:
    page = PageDocument(
        page_content="研发投入增长。" * 100,
        metadata={
            "document_id": "doc1",
            "file_name": "测试年报.pdf",
            "page_number": 3,
            "source": "test",
        },
    )
    chunks = split_pages([page], chunk_size=100, chunk_overlap=20)
    assert len(chunks) > 1
    assert all(chunk.metadata["page_number"] == 3 for chunk in chunks)
    assert len({chunk.metadata["chunk_id"] for chunk in chunks}) == len(chunks)


def test_splitter_rejects_invalid_overlap() -> None:
    page = PageDocument(page_content="文本", metadata={})
    try:
        split_pages([page], chunk_size=100, chunk_overlap=100)
    except ValueError as exc:
        assert "小于" in str(exc)
    else:
        raise AssertionError("expected ValueError")
