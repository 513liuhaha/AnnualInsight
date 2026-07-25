import html

import streamlit as st

from src.config import get_settings
from src.exceptions import AnnualInsightError
from src.services.rag_service import RagService

st.set_page_config(page_title="AnnualInsight", page_icon="📘", layout="wide")


@st.cache_resource(show_spinner=False)
def get_rag_service() -> RagService:
    return RagService(get_settings())


settings = get_settings()
service = get_rag_service()
documents = service.list_documents()

st.markdown(
    """
    <style>
    :root {
        --ai-primary: #2457d6;
        --ai-ink: #162033;
        --ai-muted: #667085;
        --ai-line: #e5eaf2;
    }
    .stApp {
        background:
            radial-gradient(circle at 88% 3%, rgba(62,104,230,.11), transparent 25rem),
            linear-gradient(180deg, #f8faff 0, #fff 25rem);
    }
    .block-container { max-width: 1180px; padding-top: 2rem; padding-bottom: 4rem; }
    [data-testid="stSidebar"] {
        background: rgba(248,250,255,.97);
        border-right: 1px solid var(--ai-line);
    }
    .ai-hero {
        position: relative;
        overflow: hidden;
        padding: 2.25rem 2.4rem;
        border: 1px solid rgba(36,87,214,.15);
        border-radius: 24px;
        background: linear-gradient(135deg, #132a67, #2457d6 63%, #5383f2);
        box-shadow: 0 18px 50px rgba(35,75,175,.18);
        color: white;
        margin-bottom: 1.35rem;
    }
    .ai-hero:after {
        content: ""; position: absolute; width: 260px; height: 260px;
        right: -70px; top: -120px; border-radius: 50%;
        background: rgba(255,255,255,.10);
    }
    .ai-kicker {
        display: inline-block; padding: .35rem .7rem;
        border: 1px solid rgba(255,255,255,.28); border-radius: 999px;
        background: rgba(255,255,255,.10); font-size: .75rem;
        letter-spacing: .08em; margin-bottom: .85rem;
    }
    .ai-hero h1 {
        color: white !important; font-size: 2.2rem; line-height: 1.15;
        margin: 0 0 .65rem; letter-spacing: -.025em;
    }
    .ai-hero p { color: rgba(255,255,255,.82); max-width: 720px; margin: 0; }
    .ai-section-title {
        margin: 1.65rem 0 .25rem; color: var(--ai-ink);
        font-size: 1.3rem; font-weight: 750;
    }
    .ai-section-note { color: var(--ai-muted); margin-bottom: 1rem; font-size: .92rem; }
    [data-testid="stMetric"] {
        background: rgba(255,255,255,.9); border: 1px solid var(--ai-line);
        border-radius: 16px; padding: 1rem 1.15rem;
        box-shadow: 0 7px 24px rgba(27,50,102,.06);
    }
    [data-testid="stMetricLabel"] { color: var(--ai-muted); }
    [data-testid="stMetricValue"] { color: var(--ai-ink); font-weight: 750; }
    [data-testid="stFileUploaderDropzone"] {
        border: 1.5px dashed #9eb4ed; border-radius: 15px; background: #eef3ff;
    }
    .stButton > button { border-radius: 11px; font-weight: 600; min-height: 2.55rem; }
    .stButton > button[kind="primary"] {
        border: none; background: linear-gradient(135deg, #2457d6, #4779ec);
        box-shadow: 0 6px 16px rgba(36,87,214,.22);
    }
    [data-testid="stExpander"] {
        background: rgba(255,255,255,.94); border: 1px solid var(--ai-line);
        border-radius: 14px; box-shadow: 0 5px 18px rgba(27,50,102,.045);
        margin-bottom: .65rem;
    }
    .ai-empty {
        padding: 2.5rem 1.5rem; text-align: center; border: 1px dashed #cbd5e5;
        border-radius: 18px; background: rgba(255,255,255,.68); color: var(--ai-muted);
    }
    .ai-answer {
        margin-top: 1.35rem; padding: 1.35rem 1.45rem;
        border: 1px solid #dbe4fb; border-radius: 18px;
        background: linear-gradient(135deg, #f7f9ff, #fff);
        box-shadow: 0 8px 26px rgba(36,87,214,.07);
    }
    .ai-answer-label {
        color: #2457d6; font-size: .76rem; font-weight: 750;
        letter-spacing: .08em; margin-bottom: .6rem;
    }
    .ai-answer-lead { color: var(--ai-ink); font-weight: 650; margin-bottom: .65rem; }
    .ai-answer ul { margin: .35rem 0 0; padding-left: 1.25rem; }
    .ai-answer li { color: #2b3548; margin: .52rem 0; line-height: 1.65; }
    .ai-source-tag {
        color: #2457d6; font-size: .78rem; font-weight: 650; white-space: nowrap;
    }
    .ai-footer {
        margin-top: 2rem; padding-top: 1rem; border-top: 1px solid var(--ai-line);
        color: var(--ai-muted); font-size: .82rem; text-align: center;
    }
    #MainMenu, footer { visibility: hidden; }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <section class="ai-hero">
      <span class="ai-kicker">ANNUAL REPORT INTELLIGENCE</span>
      <h1>AnnualInsight 年报智能分析助手</h1>
      <p>从上市公司年报中快速定位关键事实，并以原文、页码和文件信息构建可追溯的研究证据。</p>
    </section>
    """,
    unsafe_allow_html=True,
)

total_chunks = sum(int(document.get("chunk_count", 0)) for document in documents)
identified_companies = {doc["company_name"] for doc in documents if doc.get("company_name")}
metric_columns = st.columns(3)
metric_columns[0].metric("已索引年报", f"{len(documents)} 份")
metric_columns[1].metric("覆盖公司", f"{len(identified_companies)} 家")
metric_columns[2].metric("可检索文本块", f"{total_chunks:,}")

with st.sidebar:
    st.markdown("### 📚 年报知识库")
    st.caption("上传、管理并筛选你的本地研究资料")
    uploaded_files = st.file_uploader(
        "上传 PDF 年报",
        type=["pdf"],
        accept_multiple_files=True,
        help=f"单个文件不超过 {settings.max_upload_mb} MB",
    )
    if uploaded_files and st.button("增量加入知识库", type="primary", use_container_width=True):
        try:
            with st.status("正在处理年报……", expanded=True) as status:
                outcomes = []
                for uploaded in uploaded_files:
                    st.write(f"处理：{uploaded.name}")
                    outcomes.append(service.index_bytes(uploaded.name, uploaded.getvalue()))
                status.update(label="知识库构建完成", state="complete")
            added = sum(result.status == "added" for result in outcomes)
            duplicates = sum(result.status == "duplicate" for result in outcomes)
            updated = sum(result.status == "updated" for result in outcomes)
            st.success(f"新增 {added} · 重复 {duplicates} · 更新 {updated}")
            st.rerun()
        except (AnnualInsightError, ValueError) as exc:
            st.error(str(exc))
        except Exception as exc:  # noqa: BLE001 - UI boundary must fail gracefully
            st.error(f"处理失败：{exc}")

    st.divider()
    st.markdown(f"#### 已索引年报 · {len(documents)}")
    if documents:
        for document in documents:
            st.caption(
                f"**{document.get('company_name') or '公司未知'}** · "
                f"{document.get('report_year') or '年份未知'}\n\n"
                f"{document['file_name']} · {document['chunk_count']} 块"
            )
    else:
        st.caption("尚未建立知识库")

    st.divider()
    st.markdown("#### 🔎 检索范围")
    company_options = sorted({doc["company_name"] for doc in documents if doc.get("company_name")})
    year_options = sorted({int(doc["report_year"]) for doc in documents if doc.get("report_year")})
    selected_companies = st.multiselect("公司", company_options, placeholder="全部公司")
    selected_years = st.multiselect("年份", year_options, placeholder="全部年份")
    selected_files = st.multiselect(
        "文件",
        options=[doc["document_id"] for doc in documents],
        format_func=lambda value: next(
            doc["file_name"] for doc in documents if doc["document_id"] == value
        ),
        placeholder="全部文件",
    )
    top_k = st.slider("返回证据数量", 1, 10, settings.top_k)
    debug_mode = st.toggle("检索调试模式", value=False)
    api_ready = bool(settings.openai_api_key and settings.chat_model)
    if api_ready:
        st.success("● 模型回答已配置")
    else:
        st.info("● 本地证据检索模式")

st.markdown('<div class="ai-section-title">开始检索</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="ai-section-note">提出具体问题，系统将在当前筛选范围内寻找最相关的年报证据。</div>',
    unsafe_allow_html=True,
)

if "question_input" not in st.session_state:
    st.session_state.question_input = ""

suggestions = [
    "公司本年度研发投入是多少？",
    "公司的核心技术有哪些？",
    "年报如何描述数字化转型？",
    "主要经营风险有哪些？",
]
suggestion_columns = st.columns(4)
for column, suggestion in zip(suggestion_columns, suggestions, strict=False):
    if column.button(suggestion, use_container_width=True):
        st.session_state.question_input = suggestion

question = st.text_input(
    "研究问题",
    key="question_input",
    placeholder="例如：2020 年研发投入金额及占营业收入比例是多少？",
    label_visibility="collapsed",
)
search_clicked = st.button(
    "检索年报证据 →",
    type="primary",
    disabled=not question.strip(),
    use_container_width=True,
)

if search_clicked:
    try:
        with st.spinner("正在检索相关原文……"):
            answer, results = service.answer(
                question,
                top_k,
                document_ids=set(selected_files) or None,
                companies=set(selected_companies) or None,
                years=set(selected_years) or None,
            )
        if not results:
            st.markdown(
                '<div class="ai-empty">未找到足够相关的年报内容，请调整关键词或筛选范围。</div>',
                unsafe_allow_html=True,
            )
        else:
            points_html = "".join(
                f"<li>{html.escape(point.text)} "
                f'<span class="ai-source-tag">[来源{point.source_number}·第'
                f"{point.page_number}页]</span></li>"
                for point in answer.points
            )
            st.markdown(
                f"""
                <div class="ai-answer">
                  <div class="ai-answer-label">DIRECT ANSWER · 简洁回答</div>
                  <div class="ai-answer-lead">{answer.lead}</div>
                  <ul>{points_html}</ul>
                </div>
                """,
                unsafe_allow_html=True,
            )
            if answer.warning:
                st.caption(answer.warning)
            st.markdown('<div class="ai-section-title">检索结果</div>', unsafe_allow_html=True)
            st.caption(f"完整原文证据 · 共 {len(results)} 条 · 默认折叠")
            if debug_mode:
                st.json(
                    {
                        "question": question,
                        "top_k": top_k,
                        "companies": selected_companies,
                        "years": selected_years,
                        "document_ids": selected_files,
                        "returned": len(results),
                    }
                )
            for index, result in enumerate(results, start=1):
                with st.expander(
                    f"来源 {index}　{result.company_name or result.file_name}　"
                    f"第 {result.page_number} 页　相关度 {result.score:.3f}",
                    expanded=False,
                ):
                    st.caption(
                        f"股票代码 {result.stock_code or '未知'}　·　"
                        f"报告年份 {result.report_year or '未知'}　·　{result.file_name}"
                    )
                    st.write(result.content)
                    st.caption(f"证据 ID：{result.chunk_id}")
    except (AnnualInsightError, ValueError) as exc:
        st.warning(str(exc))
    except Exception as exc:  # noqa: BLE001 - UI boundary must fail gracefully
        st.error(f"检索失败：{exc}")

st.markdown(
    """
    <div class="ai-footer">
      AnnualInsight · 本地年报证据检索 · 文件和索引保存在本机
      <br>当前不支持扫描版 PDF OCR，AI 生成内容仅供研究辅助。
    </div>
    """,
    unsafe_allow_html=True,
)
