# agentrouter

`agentrouter` is a local-only task router for AI coding-agent workflows. It reads a Markdown task list and recommends which style of agent should handle each item: Codex-style implementer, Claude-style senior engineer, Kimi-style auditor, Hermes-style orchestrator or Gemini-style large-context reviewer.

It makes no API calls, starts no agents and writes nothing unless you run the explicit `write` command.

## Why this exists

Developers increasingly use several AI coding tools at once. The hard part is no longer whether an agent exists, but which agent should own planning, implementation, audit, documentation or large-context review. `agentrouter` gives a local first-pass routing plan before you spend tokens or start parallel sessions.

## Install

Run directly from this repository:

```sh
PYTHONPATH=src python3 -m agentrouter route TASKS.md
```

For local development:

```sh
python3 -m venv .venv
python3 -m pip install -e .
agentrouter route TASKS.md
```

## Usage

Preview routing without changing files:

```sh
agentrouter route TASKS.md
```

Write a routing plan:

```sh
agentrouter write TASKS.md --out .agentrouter/ROUTES.md
```

`write` does not overwrite an existing file unless `--force` is passed.

Task lines can be plain Markdown bullets:

```md
- Plan the database migration
- Implement the settings page
- Audit the patch for missed edge cases
- Summarize the monorepo architecture
```

## Privacy

`agentrouter` runs locally. It does not collect user data, read browser profiles, access cloud accounts or inspect directories outside the task file you provide.

## Security

`agentrouter` reads a local task file and writes a Markdown plan. Generated plans include task text that you provided. Do not put secrets, customer data, private screenshots or credentials in task descriptions.

## No telemetry

`agentrouter` has no telemetry, analytics, tracking, crash reporting or usage reporting.

## Local-only behavior

`agentrouter` makes no network requests and sends no repository content anywhere. The `route` command only reads the task file. The `write` command writes only the requested local Markdown file.

## What files are generated

`agentrouter write` can generate:

- `.agentrouter/ROUTES.md` by default
- another local Markdown file if `--out` is provided

No `.env` file is generated. No build folder, cache folder, log folder, dependency folder or analytics file is generated.

## Safe usage before running in a real repo

Run `agentrouter route TASKS.md` first and review the assignments. Keep sensitive details out of task text. Commit or stash unrelated work before generating routing files. Run `git status --short` after `write` and inspect the generated Markdown before committing it. Use `--force` only after reviewing what will be replaced.

## Development

```sh
PYTHONPATH=src python3 -m unittest discover -s tests
```

