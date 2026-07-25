from src.ingestion.metadata_extractor import extract_report_metadata


def test_extracts_stock_year_and_company() -> None:
    metadata = extract_report_metadata(
        "2021-04-28_688126_沪硅产业2020年年度报告.pdf",
        "公司代码：688126\n上海硅产业集团股份有限公司\n2020 年年度报告",
    )
    assert metadata["stock_code"] == "688126"
    assert metadata["report_year"] == 2020
    assert metadata["company_name"] == "上海硅产业集团股份有限公司"


def test_unknown_metadata_is_none() -> None:
    metadata = extract_report_metadata("年度材料.pdf", "普通文本")
    assert metadata["stock_code"] is None
    assert metadata["report_year"] is None
    assert metadata["company_name"] is None


def test_prefers_cover_company_over_later_subsidiary() -> None:
    metadata = extract_report_metadata(
        "2020年年度报告.pdf",
        "杭州申昊科技股份有限公司\n2020年年度报告\n杭州晟冠科技有限公司",
    )
    assert metadata["company_name"] == "杭州申昊科技股份有限公司"
