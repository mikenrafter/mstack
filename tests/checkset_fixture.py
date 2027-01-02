"""Cache real, read-only checkset measurements for identical Git tree pairs."""
import subprocess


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
            self.results[key] = subprocess.run(command, **options)
        return self.results[key]
