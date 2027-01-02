"""Replay real Vale output for repeated byte-identical fixtures in one test class."""
from pathlib import Path
import subprocess
import shutil
import tempfile


class ValeFixture:
    def __init__(self, source=None):
        self.source = source
        self.executable = shutil.which("vale")
        self.results = {}
        self.calls = 0
        self.hits = 0

    def __getattr__(self, name):
        return getattr(subprocess, name)

    def run(self, command, **options):
        self.calls += 1
        # Tests rewrite PATH stub files between calls, even for the same draft.
        # Their changing output is part of the fixture and must never be cached.
        if command[0] != self.executable:
            return subprocess.run(command, **options)
        if command[1:] == ["--version"]:
            key = tuple(command)
        else:
            # check_vale creates a fresh temporary filename each time. Only the
            # source bytes affect Vale's output; the engine and config stay in
            # the key, so PATH stubs and other engines cannot reuse a fixture.
            key = (*command[:-1], self.source if self.source is not None else Path(command[-1]).read_bytes())
        if key not in self.results:
            if self.source is not None and command[1:] != ["--version"]:
                with tempfile.TemporaryDirectory() as directory:
                    fixture = Path(directory) / "draft.md"
                    fixture.write_bytes(self.source)
                    self.results[key] = subprocess.run([*command[:-1], str(fixture)], **options)
            else:
                self.results[key] = subprocess.run(command, **options)
        else:
            self.hits += 1
        return self.results[key]
