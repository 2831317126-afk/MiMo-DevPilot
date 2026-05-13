"""Git diff parsing utilities."""

from __future__ import annotations

import re
import subprocess
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class DiffLine:
    content: str
    line_old: int | None = None
    line_new: int | None = None
    type: str = "context"  # "add", "delete", "context"


@dataclass
class DiffHunk:
    header: str
    file_old: str = ""
    file_new: str = ""
    lines: list[DiffLine] = field(default_factory=list)
    start_old: int = 0
    start_new: int = 0

    @property
    def additions(self) -> int:
        return sum(1 for l in self.lines if l.type == "add")

    @property
    def deletions(self) -> int:
        return sum(1 for l in self.lines if l.type == "delete")


@dataclass
class DiffResult:
    hunks: list[DiffHunk] = field(default_factory=list)
    file_old: str = ""
    file_new: str = ""

    @property
    def total_additions(self) -> int:
        return sum(h.additions for h in self.hunks)

    @property
    def total_deletions(self) -> int:
        return sum(h.deletions for h in self.hunks)


def get_staged_diff() -> str:
    """Get the current staged diff (git diff --cached)."""
    result = subprocess.run(
        ["git", "diff", "--cached"],
        capture_output=True,
        text=True,
    )
    return result.stdout


def get_working_diff() -> str:
    """Get the current working tree diff."""
    result = subprocess.run(
        ["git", "diff"],
        capture_output=True,
        text=True,
    )
    return result.stdout


def get_commit_diff(commit: str) -> str:
    """Get diff for a specific commit."""
    result = subprocess.run(
        ["git", "show", "--format=", commit],
        capture_output=True,
        text=True,
    )
    return result.stdout


def parse_diff(diff_text: str) -> DiffResult:
    """Parse a unified diff into structured data."""
    result = DiffResult()
    current_hunk: DiffHunk | None = None
    line_old = 0
    line_new = 0

    for line in diff_text.split("\n"):
        # File header
        if line.startswith("--- "):
            result.file_old = line[4:]
            continue
        if line.startswith("+++ "):
            result.file_new = line[4:]
            continue

        # Hunk header
        hunk_match = re.match(r"^@@ -(\d+)(?:,\d+)? \+(\d+)(?:,\d+)? @@(.*)", line)
        if hunk_match:
            current_hunk = DiffHunk(
                header=line,
                file_old=result.file_old,
                file_new=result.file_new,
                start_old=int(hunk_match.group(1)),
                start_new=int(hunk_match.group(2)),
            )
            result.hunks.append(current_hunk)
            line_old = current_hunk.start_old
            line_new = current_hunk.start_new
            continue

        if current_hunk is None:
            continue

        if line.startswith("+"):
            current_hunk.lines.append(
                DiffLine(content=line[1:], line_new=line_new, type="add")
            )
            line_new += 1
        elif line.startswith("-"):
            current_hunk.lines.append(
                DiffLine(content=line[1:], line_old=line_old, type="delete")
            )
            line_old += 1
        else:
            current_hunk.lines.append(
                DiffLine(
                    content=line[1:] if line.startswith(" ") else line,
                    line_old=line_old,
                    line_new=line_new,
                    type="context",
                )
            )
            line_old += 1
            line_new += 1

    return result
