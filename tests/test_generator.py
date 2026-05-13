"""Tests for the code generator."""

import pytest
from unittest.mock import AsyncMock, MagicMock

from src.core.generator import CodeGenerator, GenResult
from src.api.mimo_client import MimoClient


@pytest.fixture
def mock_client():
    client = MagicMock(spec=MimoClient)
    client.chat = AsyncMock()
    return client


@pytest.fixture
def generator(mock_client):
    return CodeGenerator(mock_client)


SAMPLE_GEN_RESPONSE = '''Here's a retry decorator:

```python
import time
import functools

def retry(max_retries=3, delay=1.0):
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            for attempt in range(max_retries):
                try:
                    return func(*args, **kwargs)
                except Exception:
                    if attempt == max_retries - 1:
                        raise
                    time.sleep(delay * (2 ** attempt))
        return wrapper
    return decorator
```

This uses exponential backoff with configurable retries.'''


class TestCodeGenerator:
    @pytest.mark.asyncio
    async def test_generate(self, generator, mock_client):
        mock_client.chat.return_value = SAMPLE_GEN_RESPONSE

        result = await generator.generate("a retry decorator")

        assert isinstance(result, GenResult)
        assert "def retry" in result.code
        assert result.language == "python"
        assert "exponential backoff" in result.explanation.lower()

    @pytest.mark.asyncio
    async def test_generate_with_language(self, generator, mock_client):
        mock_client.chat.return_value = "```go\nfunc main() {}\n```"

        result = await generator.generate("hello world", language="go")

        assert result.language == "go"

    @pytest.mark.asyncio
    async def test_generate_function(self, generator, mock_client):
        mock_client.chat.return_value = "```python\ndef add(a, b):\n    return a + b\n```"

        result = await generator.generate_function(
            "add", "add two numbers", params=["a: int", "b: int"], return_type="int"
        )

        assert "def add" in result.code
