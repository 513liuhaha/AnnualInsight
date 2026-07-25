import hashlib
from pathlib import Path
from typing import BinaryIO

from pypdf import PdfReader

from src.exceptions import PDFExtractionError
from src.ingestion.text_cleaner import clean_text
from src.models import PageDocument


def sha256_bytes(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


def validate_pdf(file_name: str, content: bytes, max_upload_mb: int) -> None:
    if Path(file_name).suffix.lower() != ".pdf":
        raise ValueError("仅支持 PDF 文件")
    if not content:
        raise ValueError("PDF 文件为空")
    if len(content) > max_upload_mb * 1024 * 1024:
        raise ValueError(f"文件超过 {max_upload_mb} MB 限制")
    if not content.startswith(b"%PDF"):
        raise ValueError("文件内容不是有效的 PDF")


def save_uploaded_pdf(file_name: str, content: bytes, upload_dir: Path) -> tuple[str, Path]:
    document_id = sha256_bytes(content)
    safe_name = f"{document_id}.pdf"
    destination = upload_dir / safe_name
    destination.parent.mkdir(parents=True, exist_ok=True)
    if not destination.exists():
        destination.write_bytes(content)
    return document_id, destination


def load_pdf_pages(
    source: str | Path | BinaryIO,
    *,
    file_name: str,
    document_id: str,
) -> list[PageDocument]:
    try:
        reader = PdfReader(source)
        pages: list[PageDocument] = []
        for index, page in enumerate(reader.pages):
            text = clean_text(page.extract_text() or "")
            if not text:
                continue
            pages.append(
                PageDocument(
                    page_content=text,
                    metadata={
                        "document_id": document_id,
                        "file_name": file_name,
                        "page_number": index + 1,
                        "source": str(source),
                    },
                )
            )
        if not pages:
            raise PDFExtractionError("未提取到文字；该文件可能是扫描版 PDF")
        return pages
    except PDFExtractionError:
        raise
    except Exception as exc:
        raise PDFExtractionError(f"PDF 读取失败：{exc}") from exc
