"""Run the hook's unittest modules in bounded, separate Python processes."""
import concurrent.futures
import fnmatch
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import unittest

RESULT = "MSTACK_TEST_RESULT "
# Measured module seconds on the shared host, used only to order work. File
# size is a fallback for new modules; no test selection depends on these costs.
MODULE_SECONDS = {
    "test_review_ledger_budget.py": 40.6,
    "test_review_ledger_v2.py": 32.0,
    "test_copy_lint.py": 26.6,
    "test_review_ledger_panels.py": 22.7,
    "test_review_ledger.py": 21.2,
    "test_workq.py": 18.0,
    "test_review_ledger_replies.py": 16.1,
    "test_review_maintenance.py": 11.7,
}


class RecordingResult(unittest.TextTestResult):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.ids = []

    def startTest(self, test):
        self.ids.append(test.id())
        super().startTest(test)


def worker(directory, pattern):
    suite = unittest.TestLoader().discover(directory, pattern=pattern)
    result = unittest.TextTestRunner(resultclass=RecordingResult).run(suite)
    print(RESULT + json.dumps({"ids": result.ids, "count": result.testsRun}))
    return 0 if result.wasSuccessful() else 1


def run_module(job):
    directory, pattern = job
    start = time.monotonic()
    environment = dict(os.environ)
    # Nested hook fixtures must not overwrite the outer run's evidence files.
    environment.pop("MSTACK_TEST_IDS_FILE", None)
    environment.pop("MSTACK_TEST_TIMINGS_FILE", None)
    result = subprocess.run(
        [sys.executable, "-I", str(Path(__file__).resolve()), "--worker", directory, pattern],
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=540, env=environment,
    )
    records = [line[len(RESULT):] for line in result.stdout.splitlines() if line.startswith(RESULT)]
    if not records:
        return job, 1, result.stdout, [], time.monotonic() - start
    record = json.loads(records[-1])
    output = "\n".join(line for line in result.stdout.splitlines() if not line.startswith(RESULT))
    return job, result.returncode, output, record["ids"], time.monotonic() - start


def main(directories):
    jobs = []
    for directory in directories:
        root = Path(directory)
        if not root.is_dir():
            print(f"pre-push: test directory {directory} does not exist", file=sys.stderr)
            return 1
        # The current suites are flat. Let unittest handle package discovery as
        # one job if a suite later gains packages or a custom discovery loader.
        if (root / "__init__.py").exists() or any(
            child.is_dir() and (child / "__init__.py").exists() for child in root.iterdir()
        ):
            jobs.append((directory, "test*.py"))
        else:
            jobs.extend((directory, path.name) for path in root.iterdir()
                        if path.is_file() and fnmatch.fnmatch(path.name, "test*.py"))
    # Large modules begin first, so a long suite cannot sit at the tail of the
    # queue while the other workers have already finished.
    jobs.sort(key=lambda job: MODULE_SECONDS.get(job[1],
              (Path(job[0]) / job[1]).stat().st_size / 10_000)
              if "*" not in job[1] else 0, reverse=True)
    workers = min(6, len(jobs)) or 1
    ids, failures = [], []
    timings = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
        for job, code, output, ran_ids, elapsed in pool.map(run_module, jobs):
            ids.extend(f"{job[0]}:{test_id}" for test_id in ran_ids)
            timings.append({"directory": job[0], "pattern": job[1], "wall_s": elapsed})
            if code:
                failures.append(job)
                print("\n".join(output.splitlines()[-25:]), file=sys.stderr)
                print(f"pre-push: tests in {job[0]}/{job[1]} failed; push blocked", file=sys.stderr)
    if os.environ.get("MSTACK_TEST_IDS_FILE"):
        Path(os.environ["MSTACK_TEST_IDS_FILE"]).write_text("".join(i + "\n" for i in sorted(ids)))
    if os.environ.get("MSTACK_TEST_TIMINGS_FILE"):
        Path(os.environ["MSTACK_TEST_TIMINGS_FILE"]).write_text(json.dumps(timings, indent=2) + "\n")
    print(f"pre-push: {len(ids)} tests in {len(jobs)} modules ({workers} workers)", file=sys.stderr)
    return 1 if failures else 0


if __name__ == "__main__":
    if sys.argv[1:2] == ["--worker"]:
        raise SystemExit(worker(*sys.argv[2:]))
    raise SystemExit(main(sys.argv[1:]))
