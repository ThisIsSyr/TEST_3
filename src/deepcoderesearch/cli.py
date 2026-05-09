from __future__ import annotations

import json
from pathlib import Path

import typer
from rich.console import Console
from rich.table import Table

from deepcoderesearch.llm.fake import FakeLLM
from deepcoderesearch.llm.openai_adapter import OpenAILLMAdapter
from deepcoderesearch.runtime.orchestrator import Orchestrator, build_default_tool_registry

app = typer.Typer(no_args_is_help=True, rich_markup_mode=None)
console = Console()


def _llm_from_env():
    import os

    if os.environ.get("OPENAI_API_KEY"):
        return OpenAILLMAdapter()
    return FakeLLM()


@app.command()
def ingest(path: Path) -> None:
    """Ingest documents from folder and print chunk stats."""

    from deepcoderesearch.runtime.orchestrator import Orchestrator

    orch = Orchestrator(llm=FakeLLM())
    summaries = orch.ingest_folder(path)
    console.print(f"[bold green]chunks[/bold green]: {len(orch._index_ref.chunks)}")
    console.print(f"[bold green]summaries[/bold green]: {len(summaries)}")


@app.command()
def plan(
    goal: str = typer.Option(..., "--goal"),
) -> None:
    """Produce a Markdown preview of Planner output (DAG text)."""

    from deepcoderesearch.agents.planner import PlannerAgent

    pl = PlannerAgent(_llm_from_env())
    p = pl.run(goal, document_summaries=[])
    for n in p.nodes:
        console.print(f"- {n.task_id}: {n.name} deps={n.dependencies}")


@app.command("run")
def run_cmd(
    goal: str = typer.Option(..., "--goal"),
    docs: Path = typer.Option(..., "--docs", exists=True, file_okay=False, dir_okay=True),
    output: Path = typer.Option(..., "--output", file_okay=False, dir_okay=True),
    state_db: Path | None = typer.Option(None, "--state-db"),
) -> None:
    """Execute full multi-agent workflow into output directory."""

    orch = Orchestrator(llm=_llm_from_env(), state_db=state_db)
    res = orch.run_workflow(goal=goal, docs_dir=docs, output_dir=output)
    console.print_json(data=res)


@app.command()
def report(run_dir: Path) -> None:
    """Print report.json produced by orchestrator."""

    rp = run_dir / "report.json"
    if not rp.is_file():
        console.print(f"[red]missing[/red] {rp}")
        raise typer.Exit(1)
    console.print_json(json.loads(rp.read_text(encoding="utf-8")))


@app.command()
def tools(
    command: str = typer.Argument("list"),
) -> None:
    if command != "list":
        console.print("only [bold]list[/bold] implemented")
        raise typer.Exit(1)
    reg = build_default_tool_registry(Path.cwd())
    table = Table("name", "permission", "timeout")
    for s in reg.list_specs():
        table.add_row(s["name"], s["permission_level"], str(s["timeout_seconds"]))
    console.print(table)


def main() -> None:
    app()


if __name__ == "__main__":
    main()
