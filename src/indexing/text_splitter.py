from src.models import PageDocument, TextChunk

SEPARATORS = ("\n\n", "\n", "。", "；", "，", " ")


def _choose_break(text: str, start: int, target_end: int) -> int:
    if target_end >= len(text):
        return len(text)
    lower_bound = start + max(1, (target_end - start) // 2)
    for separator in SEPARATORS:
        position = text.rfind(separator, lower_bound, target_end)
        if position >= lower_bound:
            return position + len(separator)
    return target_end


def split_pages(
    pages: list[PageDocument],
    *,
    chunk_size: int = 1000,
    chunk_overlap: int = 150,
) -> list[TextChunk]:
    if chunk_overlap >= chunk_size:
        raise ValueError("chunk_overlap 必须小于 chunk_size")
    chunks: list[TextChunk] = []
    for page in pages:
        text = page.page_content
        start = 0
        page_chunk_index = 0
        while start < len(text):
            end = _choose_break(text, start, min(start + chunk_size, len(text)))
            content = text[start:end].strip()
            if content:
                metadata = dict(page.metadata)
                metadata["page_chunk_index"] = page_chunk_index
                metadata["chunk_id"] = (
                    f"{metadata['document_id']}_p{metadata['page_number']}_c{page_chunk_index}"
                )
                chunks.append(TextChunk(page_content=content, metadata=metadata))
                page_chunk_index += 1
            if end >= len(text):
                break
            start = max(start + 1, end - chunk_overlap)
    return chunks
