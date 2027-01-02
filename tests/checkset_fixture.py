"""Cache real, read-only checkset measurements for identical Git tree pairs."""
import subprocess
import os
from pathlib import Path
import shutil

from cli_support import run_cli


class ChecksetFixture:
    def __init__(self):
        self.results = {}

    def __getattr__(self, name):
        return getattr(subprocess, name)

    def run(self, command, **options):
        if command[:2] not in (["checkset", "core-lines"], ["checkset", "changed-decls"]):
            return subprocess.run(command, **options)
        repo = command[command.index("--repo") + 1]
        base = command[command.index("--base") + 1]
        head = command[command.index("--head") + 1]
        trees = subprocess.run(["git", "-C", repo, "rev-parse", base + "^{tree}", head + "^{tree}"],
                               capture_output=True, text=True)
        if trees.returncode:
            return subprocess.run(command, **options)
        # Commit times and temporary repository paths vary across test copies;
        # their trees and the measurement options determine the same answer.
        normalized = list(command)
        for option in ("--repo", "--base", "--head"):
            normalized[normalized.index(option) + 1] = None
        key = (*normalized, trees.stdout)
        if key not in self.results:
            executable = shutil.which(command[0])
            script = (Path(executable).resolve().parent.parent / "libexec/checkset/scripts" / command[1]
                      if executable else None)
            # The Nix CLI launches Python twice before reaching these same
            # scripts. Run the installed checker itself once per tree fixture.
            # Other installations keep their normal launcher as the fallback.
            if script is not None and script.is_file():
                environment = dict(options.get("env") or os.environ)
                if not environment.get("CHECKSET_DART_HELPER"):
                    cache = environment.get("XDG_CACHE_HOME") or str(Path.home() / ".cache")
                    environment["CHECKSET_DART_HELPER"] = str(Path(cache) / "checkset/dart-helper")
                self.results[key] = run_cli([str(script), *command[2:]],
                                            **{**options, "env": environment})
            else:
                self.results[key] = subprocess.run(command, **options)
        return self.results[key]
