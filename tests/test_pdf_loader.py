import pytest

from src.ingestion.pdf_loader import sha256_bytes, validate_pdf


def test_sha256_is_content_based() -> None:
    assert sha256_bytes(b"same") == sha256_bytes(b"same")
    assert sha256_bytes(b"same") != sha256_bytes(b"different")


def test_validate_pdf_rejects_wrong_extension() -> None:
    with pytest.raises(ValueError, match="仅支持 PDF"):
        validate_pdf("report.txt", b"%PDF-content", 50)


def test_validate_pdf_rejects_non_pdf_content() -> None:
    with pytest.raises(ValueError, match="不是有效"):
        validate_pdf("report.pdf", b"not a pdf", 50)
