from src.ingestion.text_cleaner import clean_text


def test_clean_text_preserves_financial_values() -> None:
    raw = "研发投入   1,234.50 万元\r\n占比  12.5%\n\n\n说明。"
    assert clean_text(raw) == "研发投入 1,234.50 万元\n占比 12.5%\n\n说明。"


def test_clean_text_removes_invisible_characters() -> None:
    assert clean_text("核心\u0000技术") == "核心技术"
