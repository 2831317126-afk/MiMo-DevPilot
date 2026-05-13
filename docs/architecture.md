# MiMo DevPilot Architecture

## Overview

MiMo DevPilot is a CLI-first code assistant that uses Xiaomi MiMo API to provide intelligent code analysis.

```
┌─────────────┐     ┌──────────────┐     ┌─────────────┐
│   CLI Layer  │────▶│  Core Layer  │────▶│  API Layer  │
│  (Click)     │     │  (Business)  │     │  (MiMo)     │
└─────────────┘     └──────────────┘     └─────────────┘
       │                    │                    │
       ▼                    ▼                    ▼
  ┌─────────┐        ┌──────────┐        ┌──────────┐
  │  Rich   │        │ Reviewer │        │  httpx   │
  │ Output  │        │ Generator│        │ Client   │
  └─────────┘        │ Doc Gen  │        │ (async)  │
                     └──────────┘        └──────────┘
```

## Layers

### CLI Layer (`src/cli.py`)
- Click-based command routing
- Rich terminal output formatting
- User input validation

### Core Layer (`src/core/`)
- `reviewer.py` — Code analysis with structured JSON output
- `generator.py` — Code generation with language detection
- `documenter.py` — Documentation generation (docstrings, README, API docs)

### API Layer (`src/api/`)
- `mimo_client.py` — Async HTTP client for MiMo API
- Supports both sync (chat) and streaming (stream) modes
- OpenAI-compatible endpoint format

### Utils (`src/utils/`)
- `language.py` — File extension → language mapping
- `diff.py` — Git unified diff parsing

## Data Flow

1. User runs CLI command (e.g., `mimo review app.py`)
2. CLI reads file, detects language
3. Core builds structured prompt with system instructions
4. API client sends request to MiMo API
5. Response parsed into structured data (ReviewResult, GenResult, etc.)
6. CLI renders results with Rich formatting

## Design Decisions

- **Async-first**: All API calls use httpx async for potential parallelism
- **Structured output**: Prompts request JSON to enable reliable parsing
- **CLI over GUI**: Developer tools should work in terminal
- **Minimal deps**: Only essential packages, fast install
