"""Code generation engine powered by MiMo."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

from ..api.mimo_client import MimoClient, ChatMessage


@dataclass
class GenResult:
    code: str
    language: str
    filename: str
    explanation: str = ""


GEN_SYSTEM_PROMPT = """You are an expert programmer. Generate clean, production-ready code.

Rules:
- Write idiomatic code for the target language
- Include type hints/annotations where applicable
- Add brief docstrings for public functions
- Handle edge cases and errors appropriately
- Use modern language features and standard library

Return your response in this format:

```language
// generated code here
```

If the request is ambiguous, make reasonable assumptions and explain them after the code block."""


class CodeGenerator:
    """Generates code from natural language descriptions."""

    def __init__(self, client: MimoClient):
        self.client = client

    async def generate(
        self,
        prompt: str,
        *,
        language: str | None = None,
        context: str | None = None,
    ) -> GenResult:
        """Generate code from a natural language prompt."""
        user_msg = prompt
        if language:
            user_msg = f"Language: {language}\n\n{user_msg}"
        if context:
            user_msg += f"\n\nContext (existing code):\n```\n{context}\n```"

        messages = [
            ChatMessage(role="system", content=GEN_SYSTEM_PROMPT),
            ChatMessage(role="user", content=user_msg),
        ]

        response = await self.client.chat(messages)
        return self._parse_response(response)

    async def generate_function(
        self,
        name: str,
        description: str,
        *,
        language: str = "python",
        params: list[str] | None = None,
        return_type: str | None = None,
    ) -> GenResult:
        """Generate a single function."""
        prompt_parts = [f"Generate a function named `{name}`."]
        prompt_parts.append(f"Purpose: {description}")
        if params:
            prompt_parts.append(f"Parameters: {', '.join(params)}")
        if return_type:
            prompt_parts.append(f"Return type: {return_type}")

        return await self.generate(
            "\n".join(prompt_parts),
            language=language,
        )

    async def generate_tests(
        self,
        code: str,
        *,
        framework: str = "pytest",
        language: str = "python",
    ) -> GenResult:
        """Generate test cases for given code."""
        prompt = (
            f"Generate comprehensive test cases using {framework} "
            f"for this {language} code:\n\n```{language}\n{code}\n```\n\n"
            "Cover: happy path, edge cases, error conditions. "
            "Use descriptive test names."
        )
        return await self.generate(prompt, language=language)

    def _parse_response(self, response: str) -> GenResult:
        """Extract code block and explanation from response."""
        # Extract code block
        code_match = re.search(
            r"```(\w*)\n(.*?)```", response, re.DOTALL
        )
        if code_match:
            language = code_match.group(1) or "text"
            code = code_match.group(2).strip()
        else:
            language = "text"
            code = response.strip()

        # Extract explanation (text outside code blocks)
        explanation = re.sub(r"```.*?```", "", response, flags=re.DOTALL).strip()

        return GenResult(
            code=code,
            language=language,
            filename="generated",
            explanation=explanation,
        )
