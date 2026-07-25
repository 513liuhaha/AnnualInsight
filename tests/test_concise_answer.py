from src.generation.concise_answer import build_concise_answer
from src.models import RetrievedChunk


def source(content: str, page: int = 15) -> RetrievedChunk:
    return RetrievedChunk(
        content=content,
        score=0.8,
        file_name="测试年报.pdf",
        page_number=page,
        chunk_id=f"doc_p{page}_c0",
        document_id="doc",
        company_name="测试股份有限公司",
        stock_code="000001",
        report_year=2020,
    )


def test_answer_is_short_and_source_grounded() -> None:
    answer = build_concise_answer(
        "公司的核心技术有哪些？",
        [
            source(
                "公司的核心技术包括大尺寸硅片制造技术、SOI硅片生产技术和外延片加工技术。"
                "本段还有很多与问题无关的公司发展历史介绍。"
            )
        ],
    )
    assert answer.points
    assert "大尺寸硅片制造技术" in answer.points[0].text
    assert answer.points[0].source_number == 1
    assert answer.points[0].page_number == 15
    assert all(len(point.text) <= 151 for point in answer.points)


def test_answer_deduplicates_overlapping_sentences() -> None:
    repeated = "研发投入合计为13,096.56万元，占营业收入比例为7.23%"
    answer = build_concise_answer(
        "研发投入是多少？",
        [source(f"{repeated}。"), source(f"{repeated}。", page=19)],
    )
    assert len(answer.points) == 1


def test_answer_handles_no_sources() -> None:
    answer = build_concise_answer("不存在的信息", [])
    assert answer.points == []
    assert "未找到" in answer.lead
