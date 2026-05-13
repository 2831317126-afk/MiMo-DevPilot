"""MiMo DevPilot CLI — main entry point."""

from __future__ import annotations

import asyncio
import sys
from pathlib import Path

import click
from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.syntax import Syntax
from rich.table import Table
from rich.theme import Theme

from .api.mimo_client import MimoClient, MimoConfig
from .core.reviewer import CodeReviewer, ReviewResult, Severity
from .core.generator import CodeGenerator
from .core.documenter import DocGenerator

custom_theme = Theme({
    "critical": "bold red",
    "warning": "bold yellow",
    "suggestion": "bold green",
    "info": "bold blue",
})

console = Console(theme=custom_theme)


def _load_config() -> MimoConfig:
    """Load config from environment and config file."""
    import os
    import yaml

    config = MimoConfig()

    # Override from config file
    config_path = Path.home() / ".mimo-devpilot" / "config.yaml"
    if config_path.exists():
        with open(config_path) as f:
            data = yaml.safe_load(f) or {}
            for key, value in data.items():
                if hasattr(config, key):
                    setattr(config, key, value)

    if not config.api_key:
        console.print("[critical]Error: MIMO_API_KEY not set.[/critical]")
        console.print("Set it via: export MIMO_API_KEY='your-key'")
        console.print("Or add to ~/.mimo-devpilot/config.yaml")
        sys.exit(1)

    return config


def _print_review(result: ReviewResult) -> None:
    """Pretty-print a review result."""
    # Header
    console.print(f"\n[bold]Review: {result.file_path}[/bold]")
    console.print("─" * 60)

    if not result.issues:
        console.print("[green]No issues found! Code looks clean.[/green]")
        return

    # Group issues by severity
    for severity in Severity:
        issues = [i for i in result.issues if i.severity == severity]
        if not issues:
            continue

        label = severity.value.capitalize()
        console.print(f"\n{issues[0].icon} {label} ({len(issues)})")
        for issue in issues:
            line_info = f"Line {issue.line}: " if issue.line else ""
            console.print(f"   {line_info}{issue.message}")
            if issue.fix:
                console.print(f"   [dim]→ {issue.fix}[/dim]")

    # Summary
    console.print("─" * 60)
    console.print(
        f"Score: {result.score}/10 | {len(result.issues)} issues found "
        f"({result.critical_count} critical, {result.warning_count} warnings)"
    )
    if result.summary:
        console.print(f"\n[dim]{result.summary}[/dim]")


@click.group()
@click.version_option(package_name="mimo-devpilot")
def main():
    """MiMo DevPilot — AI code assistant powered by Xiaomi MiMo."""
    pass


@main.command()
@click.argument("file_path", type=click.Path(exists=True))
@click.option("--diff", is_flag=True, help="Review staged git diff instead of file")
def review(file_path: str, diff: bool):
    """Review code for issues and improvements."""
    config = _load_config()
    client = MimoClient(config)
    reviewer = CodeReviewer(client)

    async def run():
        if diff:
            from .utils.diff import get_staged_diff

            diff_text = get_staged_diff()
            if not diff_text:
                console.print("[warning]No staged changes found.[/warning]")
                return
            result = await reviewer.review_diff(diff_text)
        else:
            result = await reviewer.review_file(file_path)
        _print_review(result)
        await client.close()

    asyncio.run(run())


@main.command()
@click.argument("prompt")
@click.option("--lang", "-l", default=None, help="Target language")
@click.option("--save", "-s", default=None, type=click.Path(), help="Save to file")
def gen(prompt: str, lang: str | None, save: str | None):
    """Generate code from natural language."""
    config = _load_config()
    client = MimoClient(config)
    generator = CodeGenerator(client)

    async def run():
        result = await generator.generate(prompt, language=lang)

        # Display
        console.print(f"\n[bold green]Generated ({result.language}):[/bold green]")
        console.print("─" * 60)
        syntax = Syntax(result.code, result.language, theme="monokai", line_numbers=True)
        console.print(syntax)

        if result.explanation:
            console.print(f"\n[dim]{result.explanation}[/dim]")

        # Save
        if save:
            from .utils.language import get_file_extension

            path = Path(save)
            if path.suffix == "":
                ext = get_file_extension(result.language)
                path = path.with_suffix(ext)
            path.write_text(result.code, encoding="utf-8")
            console.print(f"\n[green]Saved to {path}[/green]")

        await client.close()

    asyncio.run(run())


@main.command()
@click.argument("file_path", type=click.Path(exists=True))
@click.option("--style", default="google", help="Docstring style: google, numpy, sphinx")
def docs(file_path: str, style: str):
    """Generate documentation for code."""
    config = _load_config()
    client = MimoClient(config)
    documenter = DocGenerator(client)

    async def run():
        code = Path(file_path).read_text(encoding="utf-8")
        result = await documenter.generate_docstring(code, style=style)
        console.print(f"\n[bold]Documentation for {file_path}:[/bold]")
        console.print("─" * 60)
        console.print(Markdown(result.content))
        await client.close()

    asyncio.run(run())


@main.command()
@click.argument("file_path", type=click.Path(exists=True))
def explain(file_path: str):
    """Explain what code does in plain English."""
    config = _load_config()
    client = MimoClient(config)
    documenter = DocGenerator(client)

    async def run():
        code = Path(file_path).read_text(encoding="utf-8")
        explanation = await documenter.explain_code(code)
        console.print(f"\n[bold]Explanation: {file_path}[/bold]")
        console.print("─" * 60)
        console.print(Markdown(explanation))
        await client.close()

    asyncio.run(run())


@main.command()
@click.argument("code", type=click.Path(exists=True))
@click.option("--framework", "-f", default="pytest", help="Test framework")
def tests(code: str, framework: str):
    """Generate test cases for code."""
    config = _load_config()
    client = MimoClient(config)
    generator = CodeGenerator(client)

    async def run():
        source = Path(code).read_text(encoding="utf-8")
        result = await generator.generate_tests(source, framework=framework)
        console.print(f"\n[bold green]Tests ({framework}):[/bold green]")
        console.print("─" * 60)
        syntax = Syntax(result.code, "python", theme="monokai", line_numbers=True)
        console.print(syntax)
        await client.close()

    asyncio.run(run())


if __name__ == "__main__":
    main()
