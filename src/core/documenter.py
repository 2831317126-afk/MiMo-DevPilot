"""Documentation generation engine powered by MiMo."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

from ..api.mimo_client import MimoClient, ChatMessage


@dataclass
class DocResult:
    content: str
    doc_type: str
    target: str


DOC_SYSTEM_PROMPT = """You are a technical documentation expert. Generate clear, accurate documentation.

For docstrings: follow the language's standard format (Google style for Python, JSDoc for JS/TS).
For README sections: use Markdown with clear headings and code examples.
For API docs: include parameters, return values, exceptions, and usage examples.

Be concise but thorough. Show don't tell — include code examples where helpful."""


class DocGenerator:
    """Generates documentation using MiMo API."""

    def __init__(self, client: MimoClient):
        self.client = client

    async def generate_docstring(self, code: str, *, style: str = "google") -> DocResult:
        """Generate docstrings for functions/classes in the code."""
        messages = [
            ChatMessage(role="system", content=DOC_SYSTEM_PROMPT),
            ChatMessage(
                role="user",
                content=(
                    f"Add {style}-style docstrings to all functions and classes "
                    f"in this code. Return the complete code with docstrings added:\n\n"
                    f"```\n{code}\n```"
                ),
            ),
        ]
        response = await self.client.chat(messages)
        return DocResult(content=response, doc_type="docstring", target="code")

    async def generate_readme_section(
        self, code: str, section: str = "usage"
    ) -> DocResult:
        """Generate a README section based on code analysis."""
        messages = [
            ChatMessage(role="system", content=DOC_SYSTEM_PROMPT),
            ChatMessage(
                role="user",
                content=(
                    f"Write a '{section}' section for a README based on this code. "
                    f"Include installation, configuration, and usage examples:\n\n"
                    f"```\n{code}\n```"
                ),
            ),
        ]
        response = await self.client.chat(messages)
        return DocResult(content=response, doc_type="readme", target=section)

    async def generate_api_docs(self, code: str) -> DocResult:
        """Generate API reference documentation."""
        messages = [
            ChatMessage(role="system", content=DOC_SYSTEM_PROMPT),
            ChatMessage(
                role="user",
                content=(
                    "Generate comprehensive API reference documentation for this code. "
                    "Include all public interfaces, parameters, return types, "
                    "exceptions, and usage examples:\n\n"
                    f"```\n{code}\n```"
                ),
            ),
        ]
        response = await self.client.chat(messages)
        return DocResult(content=response, doc_type="api", target="reference")

    async def explain_code(self, code: str) -> str:
        """Generate a plain-English explanation of what the code does."""
        messages = [
            ChatMessage(role="system", content=DOC_SYSTEM_PROMPT),
            ChatMessage(
                role="user",
                content=(
                    "Explain what this code does in plain English. "
                    "Cover the purpose, main logic flow, and key decisions. "
                    "Keep it under 200 words:\n\n"
                    f"```\n{code}\n```"
                ),
            ),
        ]
        return await self.client.chat(messages)
