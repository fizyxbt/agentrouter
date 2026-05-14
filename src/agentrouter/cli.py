from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path


DEFAULT_OUTPUT = Path(".agentrouter/ROUTES.md")


@dataclass(frozen=True)
class Task:
    text: str


@dataclass(frozen=True)
class Route:
    task: Task
    agent: str
    role: str
    reason: str


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="agentrouter", description="Route local task lists to AI coding-agent roles")
    subparsers = parser.add_subparsers(dest="command", required=True)

    route_parser = subparsers.add_parser("route", help="print routes without modifying files")
    route_parser.add_argument("task_file", help="Markdown task file")

    write_parser = subparsers.add_parser("write", help="write a local Markdown routing plan")
    write_parser.add_argument("task_file", help="Markdown task file")
    write_parser.add_argument("--out", default=str(DEFAULT_OUTPUT), help="output file path")
    write_parser.add_argument("--force", action="store_true", help="overwrite existing output file")

    args = parser.parse_args(argv)
    task_file = Path(args.task_file).expanduser().resolve()

    if args.command == "route":
        print(render_routes(route_tasks(read_tasks(task_file))))
        return 0
    if args.command == "write":
        return command_write(task_file, Path(args.out), args.force)
    return 2


def command_write(task_file: Path, output: Path, force: bool) -> int:
    routes = route_tasks(read_tasks(task_file))
    target = output if output.is_absolute() else task_file.parent / output
    if target.exists() and not force:
        print(f"exists: {display_path(task_file.parent, target)}", file=sys.stderr)
        return 1
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(render_routes(routes), encoding="utf-8")
    print(f"wrote: {display_path(task_file.parent, target)}")
    return 0


def read_tasks(path: Path) -> tuple[Task, ...]:
    if not path.exists():
        raise SystemExit(f"missing task file: {path}")
    tasks: list[Task] = []
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        stripped = line.strip()
        if stripped.startswith(("-", "*")):
            text = stripped[1:].strip()
            if text and not text.startswith("["):
                tasks.append(Task(text=text))
    if not tasks:
        raise SystemExit("no Markdown task list items found")
    return tuple(tasks)


def route_tasks(tasks: tuple[Task, ...]) -> tuple[Route, ...]:
    return tuple(route_task(task) for task in tasks)


def route_task(task: Task) -> Route:
    text = task.text.lower()
    if has_any(text, "audit", "review", "verify", "security", "edge case", "regression"):
        return Route(task, "kimi", "auditor", "Best fit for adversarial review, missed edge cases and verification prompts.")
    if has_any(text, "plan", "orchestrate", "delegate", "split", "coordinate", "roadmap"):
        return Route(task, "hermes", "orchestrator", "Best fit for task decomposition, delegation and multi-agent coordination.")
    if has_any(text, "architecture", "refactor", "design", "migration", "documentation", "explain"):
        return Route(task, "claude", "senior-engineer", "Best fit for structured reasoning, prose quality and complex codebase changes.")
    if has_any(text, "large", "monorepo", "summarize", "inventory", "search", "map"):
        return Route(task, "gemini", "large-context-reviewer", "Best fit when broad context is more important than making edits.")
    return Route(task, "codex", "implementer", "Best fit for scoped implementation, tests and local edit loops.")


def has_any(value: str, *needles: str) -> bool:
    return any(needle in value for needle in needles)


def render_routes(routes: tuple[Route, ...]) -> str:
    lines = [
        "# Agent Routes",
        "",
        "## Safety Contract",
        "",
        "- This plan does not start agents, call APIs or modify code.",
        "- Review assignments before spending tokens or starting worktrees.",
        "- Keep secrets out of task text and prompts.",
        "- Keep publish, Git history and destructive operations under human control.",
        "",
        "## Routes",
        "",
    ]
    for index, route in enumerate(routes, start=1):
        lines.extend(
            [
                f"### {index}. {route.task.text}",
                "",
                f"- Agent: `{route.agent}`",
                f"- Role: `{route.role}`",
                f"- Reason: {route.reason}",
                f"- Prompt: `{prompt_for(route)}`",
                "",
            ]
        )
    return "\n".join(lines)


def prompt_for(route: Route) -> str:
    task = re.sub(r"\s+", " ", route.task.text).strip()
    return f"Act as {route.role}. Handle this task: {task}. Keep work local and report verification."


def display_path(root: Path, target: Path) -> str:
    try:
        return str(target.relative_to(root))
    except ValueError:
        return str(target)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))

