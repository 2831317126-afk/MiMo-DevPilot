# MiMo DevPilot

> AI-powered code assistant built on Xiaomi MiMo API. Code review, generation, and documentation — all in one CLI.

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

## Why MiMo DevPilot?

MiMo DevPilot leverages Xiaomi's MiMo V2.5 model series to provide intelligent code assistance directly in your terminal. Unlike generic AI tools, it's optimized for developer workflows with structured output, diff-aware analysis, and multi-language support.

## Features

- **Code Review** — AI-powered review with severity levels and fix suggestions
- **Code Generation** — Generate functions, classes, tests from natural language
- **Doc Generation** — Auto-generate docstrings, README sections, API docs
- **Refactor Suggestions** — Identify code smells and get refactoring proposals
- **Multi-language** — Python, JavaScript/TypeScript, Go, Rust, Java, C++
- **CLI-first** — Works in terminal, integrates with any editor

## Quick Start

```bash
# Clone
git clone https://github.com/yourname/MiMo-DevPilot.git
cd MiMo-DevPilot

# Install
pip install -e .

# Set API key
export MIMO_API_KEY="your-key-here"

# Review a file
mimo review src/main.py

# Generate code
mimo gen "a FastAPI endpoint that accepts CSV uploads and returns row count"

# Generate docs
mimo docs src/main.py
```

## Architecture

```
MiMo-DevPilot/
├── src/
│   ├── core/           # Core business logic
│   │   ├── reviewer.py     # Code review engine
│   │   ├── generator.py    # Code generation
│   │   └── documenter.py   # Documentation generation
│   ├── api/            # MiMo API client
│   │   └── mimo_client.py  # API integration
│   ├── utils/          # Utilities
│   │   ├── diff.py         # Diff parsing
│   │   └── language.py     # Language detection
│   └── cli.py          # CLI entry point
├── tests/              # Test suite
├── docs/               # Documentation
└── examples/           # Usage examples
```

## MiMo API Integration

MiMo DevPilot uses the [Xiaomi MiMo API](https://platform.xiaomimimo.com) with:

- **MiMo-V2.5-Chat** for code review and generation
- Structured prompts optimized for code analysis tasks
- Streaming responses for real-time feedback
- Token-efficient prompt engineering to minimize costs

## Configuration

Create `~/.mimo-devpilot/config.yaml`:

```yaml
api_base: https://api.xiaomimimo.com/v1
model: mimo-v2.5-chat
max_tokens: 4096
temperature: 0.3
language: auto
output_format: terminal
```

## Examples

### Code Review
```bash
$ mimo review app.py

📝 Review: app.py
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🔴 Critical (1)
   Line 45: SQL injection vulnerability — use parameterized queries

🟡 Warning (2)
   Line 12: Unused import 'os'
   Line 78: Function too complex (cyclomatic: 14), consider splitting

🟢 Suggestion (1)
   Line 23: Use pathlib.Path instead of os.path for better readability
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Score: 7.2/10 | 4 issues found
```

### Code Generation
```bash
$ mimo gen "retry decorator with exponential backoff and jitter"

✅ Generated: retry_decorator.py
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
import time
import random
import functools
from typing import Type, Tuple

def retry_with_backoff(
    max_retries: int = 3,
    base_delay: float = 1.0,
    max_delay: float = 60.0,
    exceptions: Tuple[Type[Exception], ...] = (Exception,)
):
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            for attempt in range(max_retries + 1):
                try:
                    return func(*args, **kwargs)
                except exceptions as e:
                    if attempt == max_retries:
                        raise
                    delay = min(base_delay * (2 ** attempt), max_delay)
                    jitter = random.uniform(0, delay * 0.5)
                    time.sleep(delay + jitter)
        return wrapper
    return decorator
```

## License

MIT
