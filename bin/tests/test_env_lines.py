import importlib.machinery
import importlib.util
from pathlib import Path
import unittest
from unittest.mock import patch

SCRIPT = Path(__file__).resolve().parents[1] / "env-lines"
loader = importlib.machinery.SourceFileLoader("env_lines", str(SCRIPT))
spec = importlib.util.spec_from_loader(loader.name, loader)
mod = importlib.util.module_from_spec(spec)
loader.exec_module(mod)


class EnvironmentLines(unittest.TestCase):
    def test_brief_contains_resolved_tools_and_host_limits(self):
        with patch.object(mod.shutil, "which", side_effect=lambda name: "/profile/bin/" + name):
            lines, missing = mod.environment_lines("nixed")
        text = "\n".join(lines)
        self.assertFalse(missing)
        self.assertIn("tool: boat = /profile/bin/boat", text)
        self.assertIn("local-heavy-work: not allowed", text)
        self.assertIn("<=2 CPU, <=4GB, one module at a time", text)

    def test_missing_tool_is_named_instead_of_guessed(self):
        with patch.object(mod.shutil, "which", side_effect=lambda name: None if name == "boat" else "/bin/" + name):
            lines, missing = mod.environment_lines("void")
        self.assertEqual(missing, ["boat"])
        self.assertIn("tool: boat = MISSING", lines)
        self.assertIn("repair the inherited PATH", lines[-1])

    def test_unknown_host_never_gets_local_permission(self):
        with patch.object(mod.shutil, "which", return_value="/bin/tool"):
            lines, _ = mod.environment_lines("unlisted")
        self.assertIn("not allowed", lines[1])
        self.assertIn("owner approval required", lines[1])

    def test_check_exits_nonzero_for_missing_required_tool(self):
        with patch.object(mod.sys, "argv", ["env-lines", "--check"]), patch.object(mod, "environment_lines", return_value=(["missing"], ["boat"])), patch("builtins.print"):
            self.assertEqual(mod.main(), 1)

    def test_informational_output_can_report_missing_tools(self):
        with patch.object(mod.sys, "argv", ["env-lines"]), patch.object(mod, "environment_lines", return_value=(["missing"], ["boat"])), patch("builtins.print"):
            self.assertEqual(mod.main(), 0)
