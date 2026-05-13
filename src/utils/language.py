"""Language detection utilities."""

from __future__ import annotations

EXTENSION_MAP = {
    ".py": "python",
    ".js": "javascript",
    ".ts": "typescript",
    ".jsx": "javascript",
    ".tsx": "typescript",
    ".go": "go",
    ".rs": "rust",
    ".java": "java",
    ".c": "c",
    ".cpp": "cpp",
    ".cc": "cpp",
    ".h": "c",
    ".hpp": "cpp",
    ".cs": "csharp",
    ".rb": "ruby",
    ".php": "php",
    ".swift": "swift",
    ".kt": "kotlin",
    ".scala": "scala",
    ".sh": "bash",
    ".bash": "bash",
    ".zsh": "bash",
    ".sql": "sql",
    ".html": "html",
    ".css": "css",
    ".scss": "scss",
    ".json": "json",
    ".yaml": "yaml",
    ".yml": "yaml",
    ".toml": "toml",
    ".xml": "xml",
    ".md": "markdown",
    ".r": "r",
    ".lua": "lua",
    ".dart": "dart",
    ".zig": "zig",
    ".nim": "nim",
}

LANG_EXTENSIONS = {v: k for k, v in EXTENSION_MAP.items()}


def detect_language(file_path: str) -> str:
    """Detect programming language from file extension."""
    from pathlib import Path

    ext = Path(file_path).suffix.lower()
    return EXTENSION_MAP.get(ext, "text")


def get_file_extension(language: str) -> str:
    """Get typical file extension for a language."""
    return LANG_EXTENSIONS.get(language, ".txt")
