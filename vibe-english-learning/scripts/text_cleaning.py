from __future__ import annotations

import re

_INLINE_CODE_RE = re.compile(r"`[^`]*`")
_URL_RE = re.compile(r"https?://[^\s)]+")
_WWW_RE = re.compile(r"www\.[^\s)]+")
_EN_TOKEN_RE = re.compile(r"[A-Za-z]+(?:'[A-Za-z]+)?")


def strip_fenced_code_blocks(text: str) -> str:
    """
    Strip fenced code blocks using a line-based state machine (spec v1).

    Supports both ``` and ~~~ fences. Fence opener may include an info string
    (e.g. ```python). Fence closer must use the same marker type and contain
    only the marker (plus optional surrounding whitespace).

    If a fence is opened but never closed, everything after the opener is stripped.
    """

    out_lines: list[str] = []
    in_fence = False
    fence_marker: str | None = None  # "```" or "~~~"

    for raw_line in text.splitlines():
        line_lstrip = raw_line.lstrip()

        if not in_fence:
            if line_lstrip.startswith("```"):
                in_fence = True
                fence_marker = "```"
                continue
            if line_lstrip.startswith("~~~"):
                in_fence = True
                fence_marker = "~~~"
                continue
            out_lines.append(raw_line)
            continue

        # in_fence
        assert fence_marker in ("```", "~~~")
        if line_lstrip.strip() == fence_marker:
            in_fence = False
            fence_marker = None
            continue
        # Otherwise: ignore content line.

    return "\n".join(out_lines)


def strip_inline_code(text: str) -> str:
    """Strip inline code spans using the spec regex: `[^`]*`."""

    return _INLINE_CODE_RE.sub("", text)


def strip_urls(text: str) -> str:
    """Strip URLs using the spec v1 regex replacements."""

    text = _URL_RE.sub("", text)
    text = _WWW_RE.sub("", text)
    return text


def extract_english_tokens(text: str) -> list[str]:
    """
    Extract English-like tokens per spec regex: [A-Za-z]+(?:'[A-Za-z]+)?

    Returns tokens preserving original case (needed for acronym detection).
    """

    return _EN_TOKEN_RE.findall(text)

