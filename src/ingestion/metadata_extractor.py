import re
from pathlib import Path
from typing import Any

_STOCK_CODE = re.compile(r"(?<!\d)([0368]\d{5})(?!\d)")
_YEAR = re.compile(r"(20\d{2})\s*年(?:度)?(?:报告|年度报告)")
_COMPANY = re.compile(
    r"([\u4e00-\u9fffA-Za-z0-9（）()·]{4,40}(?:股份有限公司|集团有限公司|有限公司))"
)


def extract_report_metadata(file_name: str, first_pages_text: str) -> dict[str, Any]:
    """Extract conservative metadata from the filename and first report pages."""
    stem = Path(file_name).stem

    stock_match = _STOCK_CODE.search(stem) or _STOCK_CODE.search(first_pages_text)
    year_match = _YEAR.search(stem) or _YEAR.search(first_pages_text)

    company_name: str | None = None
    candidates = _COMPANY.findall(first_pages_text[:12000])
    if candidates:
        # The first legal entity on an annual-report cover is normally the issuer.
        company_name = candidates[0].strip(" ：:，,。")

    return {
        "company_name": company_name,
        "stock_code": stock_match.group(1) if stock_match else None,
        "report_year": int(year_match.group(1)) if year_match else None,
        "report_type": "annual_report",
    }
