"""Run the hook's unittest modules in bounded, separate Python processes."""
import concurrent.futures
import contextlib
import multiprocessing
import resource
import tempfile
import json
import os
from pathlib import Path
import sys
import time
import unittest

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


SUITES = []
STARTED = 0.0


def class_suites(suite):
    children = list(suite)
    if children and all(isinstance(test, unittest.TestCase) for test in children):
        yield suite
    else:
        for child in children:
            yield from class_suites(child)


def prepare(directories):
    SUITES.clear()
    jobs = []
    for directory in directories:
        suite = unittest.TestLoader().discover(directory)
        groups = list(class_suites(suite))
        totals = {}
        for group in groups:
            test = next(iter(group))
            module = test.__class__.__module__
            totals[module] = totals.get(module, 0) + group.countTestCases()
        for group in groups:
            test = next(iter(group))
            module = test.__class__.__module__
            pattern = Path(sys.modules[module].__file__).name
            count = group.countTestCases()
            # Classes retain their complete unittest fixtures and all cases.
            # A module with module fixtures stays together as one job.
            module_object = sys.modules[module]
            whole_module = any(hasattr(module_object, name)
                               for name in ("setUpModule", "tearDownModule"))
            previous = next((job for job in jobs if whole_module
                             and job["directory"] == directory
                             and job["module"] == module), None)
            if previous is not None:
                SUITES[previous["index"]].addTests(group)
                previous["count"] += count
                continue
            index = len(SUITES)
            SUITES.append(group)
            jobs.append({"index": index, "directory": directory, "module": module,
                         "pattern": pattern, "class": test.__class__.__qualname__,
                         "count": count,
                         "cost": MODULE_SECONDS.get(pattern, 1) * count / totals[module]})
    return sorted(jobs, key=lambda job: job["cost"], reverse=True)


def initialize_worker():
    # Nested hook fixtures must not overwrite the outer run's evidence.
    os.environ.pop("MSTACK_TEST_IDS_FILE", None)
    os.environ.pop("MSTACK_TEST_TIMINGS_FILE", None)


def run_class(index):
    start = time.monotonic()
    load = os.getloadavg()
    before_self = resource.getrusage(resource.RUSAGE_SELF)
    before_children = resource.getrusage(resource.RUSAGE_CHILDREN)
    with tempfile.TemporaryFile(mode="w+", encoding="utf-8") as output:
        with contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
            result = unittest.TextTestRunner(stream=output, resultclass=RecordingResult).run(SUITES[index])
        output.seek(0)
        text = output.read()
    after_self = resource.getrusage(resource.RUSAGE_SELF)
    after_children = resource.getrusage(resource.RUSAGE_CHILDREN)
    cpu = sum(after.ru_utime + after.ru_stime - before.ru_utime - before.ru_stime
              for before, after in ((before_self, after_self), (before_children, after_children)))
    return (index, 0 if result.wasSuccessful() else 1, text, result.ids,
            time.monotonic() - start, start - STARTED, load, os.getloadavg(), cpu)


def main(directories):
    global STARTED
    STARTED = time.monotonic()
    jobs = prepare(directories)
    workers = min(int(os.environ.get("MSTACK_PREPUSH_WORKERS", "6")), len(jobs)) or 1
    lookup = {job["index"]: job for job in jobs}
    ids, failures, timings = [], [], []
    # Discover/import once before forking. Every worker runs complete class
    # fixtures; tests that launch real CLIs or concurrent processes still do so.
    with concurrent.futures.ProcessPoolExecutor(
        max_workers=workers, mp_context=multiprocessing.get_context("fork"),
        initializer=initialize_worker,
    ) as pool:
        for index, code, output, ran_ids, elapsed, offset, load, end_load, cpu in pool.map(
            run_class, [job["index"] for job in jobs]
        ):
            job = lookup[index]
            ids.extend(f"{job['directory']}:{test_id}" for test_id in ran_ids)
            timings.append({**job, "wall_s": elapsed, "start_s": offset,
                            "end_s": offset + elapsed,
                            "load_start": load, "load_end": end_load, "cpu_s": cpu})
            if code:
                failures.append(index)
                print("\n".join(output.splitlines()[-25:]), file=sys.stderr)
                print(f"pre-push: tests in {job['directory']}/{job['pattern']}"
                      f"::{job['class']} failed; push blocked", file=sys.stderr)
    if os.environ.get("MSTACK_TEST_IDS_FILE"):
        Path(os.environ["MSTACK_TEST_IDS_FILE"]).write_text("".join(i + "\n" for i in sorted(ids)))
    if os.environ.get("MSTACK_TEST_TIMINGS_FILE"):
        Path(os.environ["MSTACK_TEST_TIMINGS_FILE"]).write_text(json.dumps(timings, indent=2) + "\n")
    print(f"pre-push: {len(ids)} tests in {len(jobs)} class groups ({workers} workers)", file=sys.stderr)
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
