"""Replay real Vale output for repeated byte-identical fixtures in one test class."""
from pathlib import Path
import subprocess
import shutil
import tempfile
import json


class ValeFixture:
    def __init__(self, source=None):
        self.source = source
        self.executable = shutil.which("vale")
        self.results = {}
        self.calls = 0
        self.hits = 0

    def __getattr__(self, name):
        return getattr(subprocess, name)

    def prime(self, sources, config):
        """Run the real engine on several independent Markdown fixtures at once."""
        if self.executable is None:
            return  # The ordinary CLI invocation retains the missing-engine error.
        prefix = [self.executable, "--config", str(config), "--output=JSON", "--no-exit"]
        missing = {}
        for source in sources:
            data = source.encode("utf-8") if isinstance(source, str) else source
            key = (*prefix, data)
            if key not in self.results:
                missing[key] = data
        if not missing:
            return
        with tempfile.TemporaryDirectory() as directory:
            paths = []
            for index, data in enumerate(missing.values()):
                path = Path(directory) / f"draft-{index}.md"
                path.write_bytes(data)
                paths.append(path)
            command = [*prefix, *map(str, paths)]
            result = subprocess.run(command, cwd=directory, capture_output=True,
                                    text=True, encoding="utf-8", timeout=120)
            if result.returncode:
                raise RuntimeError(f"Vale fixture batch failed: {result.stderr}")
            listing = json.loads(result.stdout or "{}")
            for key, path in zip(missing, paths):
                alerts = listing.get(str(path), [])
                self.results[key] = subprocess.CompletedProcess(
                    [*prefix, str(path)], result.returncode,
                    json.dumps({str(path): alerts}), result.stderr)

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
