"""Tests for utility functions."""

import pytest
from src.utils.language import detect_language, get_file_extension
from src.utils.diff import parse_diff, DiffResult


class TestLanguageDetection:
    def test_python(self):
        assert detect_language("main.py") == "python"

    def test_javascript(self):
        assert detect_language("app.js") == "javascript"

    def test_typescript(self):
        assert detect_language("index.ts") == "typescript"

    def test_unknown(self):
        assert detect_language("file.xyz") == "text"

    def test_get_extension(self):
        assert get_file_extension("python") == ".py"
        assert get_file_extension("javascript") == ".js"


SAMPLE_DIFF = """--- a/app.py
+++ b/app.py
@@ -1,5 +1,6 @@
 import os
+import sys
 from pathlib import Path

-def main():
+def main(verbose=False):
     print("hello")
@@ -10,3 +11,4 @@

 def cleanup():
     pass
+# end
"""


class TestDiffParser:
    def test_parse_diff(self):
        result = parse_diff(SAMPLE_DIFF)

        assert isinstance(result, DiffResult)
        assert len(result.hunks) == 2
        assert result.total_additions == 3
        assert result.total_deletions == 1

    def test_hunk_lines(self):
        result = parse_diff(SAMPLE_DIFF)
        hunk = result.hunks[0]

        assert hunk.start_old == 1
        assert hunk.start_new == 1
        assert any(l.type == "add" for l in hunk.lines)
        assert any(l.type == "delete" for l in hunk.lines)
        assert any(l.type == "context" for l in hunk.lines)
