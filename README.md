# AnnualInsight

AnnualInsight 是一个面向上市公司年报的本地检索与 RAG 问答项目。当前版本先完成
第一阶段的无 API 基础能力：多 PDF 增量索引与哈希去重、按页提取、文本清洗与
分块、本地中文 Embedding、FAISS 检索、公司和年份筛选，以及带文件名和页码的
原文溯源。

## 快速开始

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env
streamlit run app.py
```

首次构建索引时会下载 `BAAI/bge-small-zh-v1.5`，之后可从本地缓存加载。

## 无 API 模式

不配置 API 时，应用仍可上传年报、建立向量索引、检索问题并显示相关原文。
模型归纳回答会在后续配置 OpenAI 兼容 API 后启用。

## 测试

```bash
pytest
ruff check .
```

## 当前范围

- 支持文本型 PDF，不含 OCR。
- 建议先用 1—5 份年报验证，不要直接处理整个大型目录。
- 上传文件和索引位于 `data/`，默认不会提交到 Git。
- 自动识别结果来自文件名和年报前五页；识别不确定时应以原文为准。
