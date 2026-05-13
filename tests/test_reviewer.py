"""Tests for the code reviewer."""

import json
import pytest
from unittest.mock import AsyncMock, MagicMock

from src.core.reviewer import CodeReviewer, ReviewResult, Severity
from src.api.mimo_client import MimoClient


@pytest.fixture
def mock_client():
    client = MagicMock(spec=MimoClient)
    client.chat = AsyncMock()
    return client


@pytest.fixture
def reviewer(mock_client):
    return CodeReviewer(mock_client)


SAMPLE_REVIEW_RESPONSE = json.dumps({
    "score": 7.5,
    "summary": "Code is functional but has some improvements possible.",
    "issues": [
        {
            "severity": "critical",
            "line": 10,
            "message": "SQL injection vulnerability",
            "fix": "Use parameterized queries"
        },
        {
            "severity": "warning",
            "line": 5,
            "message": "Unused import",
            "fix": "Remove unused import"
        },
        {
            "severity": "suggestion",
            "line": 20,
            "message": "Consider using pathlib",
            "fix": "Replace os.path with pathlib.Path"
        }
    ]
})


class TestCodeReviewer:
    @pytest.mark.asyncio
    async def test_review_code(self, reviewer, mock_client):
        mock_client.chat.return_value = SAMPLE_REVIEW_RESPONSE

        result = await reviewer.review_code("def foo(): pass")

        assert isinstance(result, ReviewResult)
        assert result.score == 7.5
        assert len(result.issues) == 3
        assert result.critical_count == 1
        assert result.warning_count == 1

    @pytest.mark.asyncio
    async def test_review_parses_severity(self, reviewer, mock_client):
        mock_client.chat.return_value = SAMPLE_REVIEW_RESPONSE

        result = await reviewer.review_code("test code")

        assert result.issues[0].severity == Severity.CRITICAL
        assert result.issues[1].severity == Severity.WARNING
        assert result.issues[2].severity == Severity.SUGGESTION

    @pytest.mark.asyncio
    async def test_review_handles_markdown_json(self, reviewer, mock_client):
        wrapped = f"Here's the review:\n```json\n{SAMPLE_REVIEW_RESPONSE}\n```"
        mock_client.chat.return_value = wrapped

        result = await reviewer.review_code("test")

        assert result.score == 7.5
        assert len(result.issues) == 3

    @pytest.mark.asyncio
    async def test_review_handles_invalid_json(self, reviewer, mock_client):
        mock_client.chat.return_value = "This is not JSON at all"

        result = await reviewer.review_code("test")

        assert result.score == 0.0
        assert "Failed to parse" in result.summary


class TestReviewResult:
    def test_critical_count(self):
        result = ReviewResult(
            file_path="test.py",
            issues=[
                MagicMock(severity=Severity.CRITICAL),
                MagicMock(severity=Severity.CRITICAL),
                MagicMock(severity=Severity.WARNING),
            ]
        )
        assert result.critical_count == 2

    def test_empty_result(self):
        result = ReviewResult(file_path="test.py")
        assert result.critical_count == 0
        assert result.warning_count == 0
        assert len(result.issues) == 0
