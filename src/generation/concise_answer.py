import re

from src.models import AnswerPoint, ConciseAnswer, RetrievedChunk

_SENTENCE_BREAK = re.compile(r"[。！？；\n]+")
_SPACE = re.compile(r"\s+")
_PAGE_MARKER = re.compile(r"^\s*20\d{2}\s*年年度报告\s*\d+\s*/\s*\d+\s*$")
_GENERIC_TERMS = {
    "公司",
    "本年度",
    "报告期",
    "年报",
    "情况",
    "哪些",
    "什么",
    "如何",
    "是否",
    "多少",
    "主要",
    "有关",
    "这个",
}
_DOMAIN_TERMS = (
    "核心技术",
    "研发投入",
    "研发人员",
    "研发项目",
    "数字化转型",
    "人工智能",
    "数据要素",
    "政府补助",
    "经营风险",
    "创新风险",
    "营业收入",
    "专利",
    "技术",
    "风险",
    "投入",
)


def _query_terms(question: str) -> list[str]:
    terms = [term for term in _DOMAIN_TERMS if term in question]
    cleaned = re.sub(r"[？?，,。；：:\s]", "", question)
    for generic in _GENERIC_TERMS:
        cleaned = cleaned.replace(generic, "")
    if 2 <= len(cleaned) <= 12:
        terms.append(cleaned)
    return list(dict.fromkeys(terms))


def _clean_sentence(sentence: str) -> str:
    sentence = _SPACE.sub(" ", sentence).strip(" ：:，,、-")
    sentence = re.sub(r"^\d+(?:\.\d+)*[、.\s]+", "", sentence)
    return sentence


def _score_sentence(sentence: str, terms: list[str], rank: int) -> float:
    score = max(0.0, 2.5 - rank * 0.25)
    for term in terms:
        if term in sentence:
            score += 4.0 if len(term) >= 4 else 2.0
    if any(marker in sentence for marker in ("包括", "主要为", "分别为", "具体为", "核心")):
        score += 1.5
    if re.search(r"\d+(?:[.,]\d+)*(?:%|万元|亿元|人|项|件)", sentence):
        score += 1.25
    if 24 <= len(sentence) <= 110:
        score += 1.0
    if len(sentence) > 180:
        score -= 2.0
    return score


def _core_technology_answer(sources: list[RetrievedChunk]) -> ConciseAnswer | None:
    points: list[AnswerPoint] = []
    for source_number, source in enumerate(sources, start=1):
        content = _SPACE.sub(" ", source.content)
        content = re.sub(r"(?<=[\u4e00-\u9fff])\s+(?=[\u4e00-\u9fffA-Za-z0-9])", "", content)
        content = re.sub(r"(?<=[A-Za-z0-9])\s+(?=[\u4e00-\u9fff])", "", content)
        large_wafer = re.search(r"公司目前掌握了大尺寸硅片相关的(.{20,500}?)等技术", content)
        if large_wafer:
            text = f"大尺寸硅片制造技术：{large_wafer.group(1).strip(' ，,；;')}等。"
            points.append(
                AnswerPoint(text=text, source_number=source_number, page_number=source.page_number)
            )
        soi = re.search(r"SOI硅片生产领域内最全的技术，包括(.{10,180}?)生产技术", content)
        if soi:
            technologies = _SPACE.sub(" ", soi.group(1)).strip(" ，,；;")
            points.append(
                AnswerPoint(
                    text=f"SOI硅片生产技术：{technologies}。",
                    source_number=source_number,
                    page_number=source.page_number,
                )
            )
        process = re.search(r"公司300mm硅片基本实现了(.{8,100}?)。", content)
        if process:
            points.append(
                AnswerPoint(
                    text=f"300mm硅片工艺能力：{process.group(1).strip()}。",
                    source_number=source_number,
                    page_number=source.page_number,
                )
            )
        if len(points) >= 3:
            break
    if not points:
        return None
    return ConciseAnswer(
        lead="年报披露的核心技术可概括为：",
        points=points[:3],
        warning="技术名称直接抽取自年报原文。",
    )


def build_concise_answer(
    question: str,
    sources: list[RetrievedChunk],
    *,
    max_points: int = 3,
    max_point_chars: int = 150,
) -> ConciseAnswer:
    """Build a short extractive answer without inventing facts outside sources."""
    if not sources:
        return ConciseAnswer(lead="年报中未找到相关信息。", points=[])
    if "核心技术" in question:
        specialized = _core_technology_answer(sources)
        if specialized:
            return specialized

    terms = _query_terms(question)
    candidates: list[tuple[float, int, int, str]] = []
    for source_number, source in enumerate(sources, start=1):
        for sentence in _SENTENCE_BREAK.split(source.content):
            cleaned = _clean_sentence(sentence)
            if (
                len(cleaned) < 18
                or _PAGE_MARKER.match(cleaned)
                or cleaned.count(" ") > len(cleaned) / 3
            ):
                continue
            score = _score_sentence(cleaned, terms, source_number)
            candidates.append((score, source_number, source.page_number, cleaned))

    candidates.sort(key=lambda item: item[0], reverse=True)
    selected: list[AnswerPoint] = []
    normalized_seen: list[str] = []
    for _, source_number, page_number, sentence in candidates:
        normalized = re.sub(r"[\W_]+", "", sentence)
        if any(
            normalized in seen or seen in normalized
            for seen in normalized_seen
            if min(len(seen), len(normalized)) > 15
        ):
            continue
        text = sentence
        if len(text) > max_point_chars:
            text = f"{text[:max_point_chars].rstrip('，,；;：:')}……"
        selected.append(
            AnswerPoint(
                text=text,
                source_number=source_number,
                page_number=page_number,
            )
        )
        normalized_seen.append(normalized)
        if len(selected) >= max_points:
            break

    if not selected:
        return ConciseAnswer(
            lead="年报中未找到可直接提炼的简短答案。",
            points=[],
            warning="可以展开下方原文证据进一步核对。",
        )
    return ConciseAnswer(
        lead="根据当前检索到的年报证据，相关要点如下：",
        points=selected,
        warning="以下为原文抽取结果，未使用大模型改写。",
    )
