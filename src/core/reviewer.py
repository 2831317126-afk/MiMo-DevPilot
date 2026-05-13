"""Code review engine powered by MiMo."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path

from ..api.mimo_client import MimoClient, ChatMessage


class Severity(str, Enum):
    CRITICAL = "critical"
    WARNING = "warning"
    SUGGESTION = "suggestion"
    INFO = "info"


@dataclass
class ReviewIssue:
    severity: Severity
    line: int | None
    message: str
    fix: str = ""

    @property
    def icon(self) -> str:
        return {
            Severity.CRITICAL: "🔴",
            Severity.WARNING: "🟡",
            Severity.SUGGESTION: "🟢",
            Severity.INFO: "🔵",
        }[self.severity]


@dataclass
class ReviewResult:
    file_path: str
    issues: list[ReviewIssue] = field(default_factory=list)
    score: float = 0.0
    summary: str = ""

    @property
    def critical_count(self) -> int:
        return sum(1 for i in self.issues if i.severity == Severity.CRITICAL)

    @property
    def warning_count(self) -> int:
        return sum(1 for i in self.issues if i.severity == Severity.WARNING)


REVIEW_SYSTEM_PROMPT = """You are a senior code reviewer. Analyze the given code and return a JSON review.

Return ONLY valid JSON in this exact format:
{
  "score": 8.5,
  "summary": "Brief overall assessment",
  "issues": [
    {
      "severity": "critical|warning|suggestion|info",
      "line": 42,
      "message": "Description of the issue",
      "fix": "Suggested fix or improvement"
    }
  ]
}

Review criteria:
- Security vulnerabilities (SQL injection, XSS, path traversal, etc.)
- Performance issues (O(n²) loops, memory leaks, unnecessary allocations)
- Code smells (long functions, deep nesting, magic numbers)
- Best practices (type hints, error handling, naming conventions)
- Potential bugs (off-by-one, race conditions, null checks)

Be specific with line numbers. Be constructive with suggestions."""


class CodeReviewer:
    """Reviews code files using MiMo API."""

    def __init__(self, client: MimoClient):
        self.client = client

    async def review_file(self, file_path: str | Path) -> ReviewResult:
        """Review a single file."""
        path = Path(file_path)
        code = path.read_text(encoding="utf-8")
        return await self.review_code(code, str(path))

    async def review_code(self, code: str, filename: str = "<stdin>") -> ReviewResult:
        """Review code from a string."""
        messages = [
            ChatMessage(role="system", content=REVIEW_SYSTEM_PROMPT),
            ChatMessage(
                role="user",
                content=f"Review this code from `{filename}`:\n\n```\n{code}\n```",
            ),
        ]

        response = await self.client.chat(messages)
        return self._parse_response(response, filename)

    async def review_diff(self, diff: str) -> ReviewResult:
        """Review a git diff."""
        messages = [
            ChatMessage(role="system", content=REVIEW_SYSTEM_PROMPT),
            ChatMessage(
                role="user",
                content=f"Review this git diff:\n\n```diff\n{diff}\n```",
            ),
        ]

        response = await self.client.chat(messages)
        return self._parse_response(response, "<diff>")

    def _parse_response(self, response: str, filename: str) -> ReviewResult:
        """Parse MiMo's JSON response into a ReviewResult."""
        # Extract JSON from response (handle markdown code blocks)
        json_match = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", response, re.DOTALL)
        if json_match:
            json_str = json_match.group(1)
        else:
            # Try to find raw JSON
            json_match = re.search(r"\{.*\}", response, re.DOTALL)
            json_str = json_match.group(0) if json_match else response

        try:
            data = json.loads(json_str)
        except json.JSONDecodeError:
            return ReviewResult(
                file_path=filename,
                summary="Failed to parse review response",
                score=0.0,
            )

        issues = []
        for item in data.get("issues", []):
            try:
                severity = Severity(item.get("severity", "info"))
            except ValueError:
                severity = Severity.INFO
            issues.append(
                ReviewIssue(
                    severity=severity,
                    line=item.get("line"),
                    message=item.get("message", ""),
                    fix=item.get("fix", ""),
                )
            )

        return ReviewResult(
            file_path=filename,
            issues=issues,
            score=float(data.get("score", 0)),
            summary=data.get("summary", ""),
        )
