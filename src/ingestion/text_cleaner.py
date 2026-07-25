import re

_INVISIBLE = re.compile(r"[\u0000-\u0008\u000b\u000c\u000e-\u001f\u007f]")
_SPACES = re.compile(r"[ \t\u3000]+")
_EXCESS_NEWLINES = re.compile(r"\n{3,}")


def clean_text(text: str) -> str:
    """Clean extraction noise while preserving paragraphs, punctuation and numbers."""
    normalized = text.replace("\r\n", "\n").replace("\r", "\n")
    normalized = _INVISIBLE.sub("", normalized)
    lines = [_SPACES.sub(" ", line).strip() for line in normalized.splitlines()]
    normalized = "\n".join(lines)
    normalized = _EXCESS_NEWLINES.sub("\n\n", normalized)
    return normalized.strip()
