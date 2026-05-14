from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from agentrouter.cli import command_write, read_tasks, render_routes, route_task, route_tasks, Task


class AgentrouterTests(unittest.TestCase):
    def test_read_tasks_extracts_markdown_bullets(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "TASKS.md"
            path.write_text("# Tasks\n- Implement login\n* Audit tests\n", encoding="utf-8")

            tasks = read_tasks(path)

            self.assertEqual(("Implement login", "Audit tests"), tuple(task.text for task in tasks))

    def test_route_task_maps_audit_to_kimi(self) -> None:
        route = route_task(Task("Audit the patch for edge cases"))

        self.assertEqual("kimi", route.agent)
        self.assertEqual("auditor", route.role)

    def test_route_task_maps_planning_to_hermes(self) -> None:
        route = route_task(Task("Plan and delegate the migration"))

        self.assertEqual("hermes", route.agent)

    def test_route_task_defaults_to_codex(self) -> None:
        route = route_task(Task("Implement the settings page"))

        self.assertEqual("codex", route.agent)

    def test_render_routes_does_not_start_agents(self) -> None:
        output = render_routes(route_tasks((Task("Implement feature"),)))

        self.assertIn("does not start agents", output)
        self.assertIn("codex", output)

    def test_write_refuses_overwrite_without_force(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            task_file = root / "TASKS.md"
            task_file.write_text("- Implement feature\n", encoding="utf-8")
            target = root / "ROUTES.md"
            target.write_text("keep me", encoding="utf-8")

            result = command_write(task_file, Path("ROUTES.md"), force=False)

            self.assertEqual(1, result)
            self.assertEqual("keep me", target.read_text(encoding="utf-8"))

    def test_write_with_force(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            task_file = root / "TASKS.md"
            task_file.write_text("- Review security\n", encoding="utf-8")

            result = command_write(task_file, Path("ROUTES.md"), force=True)

            self.assertEqual(0, result)
            self.assertIn("Agent Routes", (root / "ROUTES.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()

