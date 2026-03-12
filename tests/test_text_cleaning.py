from __future__ import annotations

import unittest

from tests.support import add_skill_scripts_to_syspath


add_skill_scripts_to_syspath()

import text_cleaning  # noqa: E402


class TestStripFencedCodeBlocks(unittest.TestCase):
    def test_strips_multiple_blocks_mixed_markers(self) -> None:
        s = "\n".join(
            [
                "before",
                "```",
                "code 1",
                "```",
                "middle",
                "~~~",
                "code 2",
                "~~~",
                "after",
            ]
        )
        self.assertEqual(text_cleaning.strip_fenced_code_blocks(s), "before\nmiddle\nafter")

    def test_strips_fence_opener_with_info_string(self) -> None:
        s = "\n".join(
            [
                "before",
                "```python",
                "print('hi')",
                "```",
                "after",
            ]
        )
        self.assertEqual(text_cleaning.strip_fenced_code_blocks(s), "before\nafter")

    def test_strips_unclosed_fence_until_eof(self) -> None:
        s = "\n".join(["before", "```", "code 1", "still code"])
        self.assertEqual(text_cleaning.strip_fenced_code_blocks(s), "before")

    def test_respects_same_marker_rule(self) -> None:
        # Opened with ```, so ~~~ does NOT close it; everything after opener is stripped.
        s = "\n".join(
            [
                "before",
                "```",
                "code 1",
                "~~~",
                "after-but-still-inside-code",
            ]
        )
        self.assertEqual(text_cleaning.strip_fenced_code_blocks(s), "before")

    def test_strips_leading_whitespace_fences(self) -> None:
        s = "\n".join(
            [
                "before",
                "   ```",
                "code 1",
                "   ```",
                "after",
            ]
        )
        self.assertEqual(text_cleaning.strip_fenced_code_blocks(s), "before\nafter")


class TestStripInlineCode(unittest.TestCase):
    def test_strips_inline_code_spans(self) -> None:
        s = "before `rm -rf /` after"
        self.assertEqual(text_cleaning.strip_inline_code(s), "before  after")

    def test_does_not_strip_across_multiple_backticks(self) -> None:
        s = "a `b` c `d` e"
        self.assertEqual(text_cleaning.strip_inline_code(s), "a  c  e")


class TestStripUrls(unittest.TestCase):
    def test_strips_http_urls(self) -> None:
        s = "see https://example.com/path?q=1 now"
        self.assertEqual(text_cleaning.strip_urls(s), "see  now")

    def test_strips_www_urls(self) -> None:
        s = "see www.example.com/path now"
        self.assertEqual(text_cleaning.strip_urls(s), "see  now")

    def test_stops_at_whitespace_or_paren(self) -> None:
        s = "see (https://example.com/abc) ok"
        self.assertEqual(text_cleaning.strip_urls(s), "see () ok")


class TestExtractEnglishTokens(unittest.TestCase):
    def test_handles_apostrophes_and_acronyms(self) -> None:
        s = "Don't panic, API works."
        self.assertEqual(text_cleaning.extract_english_tokens(s), ["Don't", "panic", "API", "works"])

    def test_only_extracts_english_like_tokens(self) -> None:
        s = "中文 123 hello-world O'Reilly don't 你好"
        # hello-world splits into hello and world; apostrophe words are kept as one token.
        self.assertEqual(text_cleaning.extract_english_tokens(s), ["hello", "world", "O'Reilly", "don't"])


if __name__ == "__main__":
    unittest.main()
