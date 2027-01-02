"""Run complete unittest class fixtures in shared fork workers with deadlines."""
import concurrent.futures
from concurrent.futures.process import BrokenProcessPool
import queue
import contextlib
import multiprocessing
import resource
import signal
import tempfile
import json
import os
from pathlib import Path
import sys
import time
import unittest

# Measured module seconds order work; unknown modules get unit cost.
# No test selection depends on these costs.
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
START_QUEUE = None


class NoTestsFound(RuntimeError):
    pass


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
        if not groups:
            raise NoTestsFound(f"inconclusive: no tests found in {directory}; push blocked")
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


def initialize_worker(start_queue):
    global START_QUEUE
    START_QUEUE = start_queue
    # The parent receives terminal interrupts and stops every worker group.
    os.setsid()
    # Nested hook fixtures must not overwrite the outer run's evidence.
    os.environ.pop("MSTACK_TEST_IDS_FILE", None)
    os.environ.pop("MSTACK_TEST_TIMINGS_FILE", None)


def run_class(index):
    start = time.monotonic()
    START_QUEUE.put((index, start))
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
            time.monotonic() - start, start - STARTED, load, os.getloadavg(), cpu,
            [(test.id(), reason) for test, reason in result.skipped])


def stop_workers(pool):
    # Keep handles even when a dead worker has left children holding hook pipes.
    processes = list((pool._processes or {}).values())

    def signal_group(process, signum):
        try:
            os.killpg(process.pid, signum)
        except ProcessLookupError:
            # An interrupt can arrive before initialize_worker creates the group.
            if process.is_alive():
                os.kill(process.pid, signum)

    for process in processes:
        signal_group(process, signal.SIGTERM)
    for process in processes:
        process.join(timeout=1)
    # Children can ignore SIGTERM, including after their worker has exited.
    for process in processes:
        signal_group(process, signal.SIGKILL)
        process.join(timeout=1)
    pool.shutdown(wait=True, cancel_futures=True)


def main(directories):
    global STARTED
    STARTED = time.monotonic()
    try:
        jobs = prepare(directories)
        if not jobs:
            raise NoTestsFound("inconclusive: no tests found; push blocked")
    except NoTestsFound as error:
        print(f"pre-push: {error}", file=sys.stderr)
        return 1
    workers = min(int(os.environ.get("MSTACK_PREPUSH_WORKERS", "6")), len(jobs)) or 1
    class_timeout = float(os.environ.get("MSTACK_PREPUSH_CLASS_TIMEOUT", "120"))
    context = multiprocessing.get_context("fork")
    starts = context.Queue()
    ids, failures, timings, skipped = [], [], [], []
    received, running = set(), {}
    pool = concurrent.futures.ProcessPoolExecutor(
        max_workers=workers, mp_context=context,
        initializer=initialize_worker, initargs=(starts,))
    pending = {}
    aborted = False

    def collect_result(future):
        job = pending[future]
        index, code, output, ran_ids, elapsed, offset, load, end_load, cpu, skips = future.result()
        del pending[future]
        received.add(index)
        running.pop(index, None)
        ids.extend(f"{job['directory']}:{test_id}" for test_id in ran_ids)
        skipped.extend(skips)
        timings.append({**job, "wall_s": elapsed, "start_s": offset,
                        "end_s": offset + elapsed, "load_start": load,
                        "load_end": end_load, "cpu_s": cpu})
        if code:
            failures.append(index)
            print("\n".join(output.splitlines()[-25:]), file=sys.stderr)
            print(f"pre-push: tests in {job['directory']}/{job['pattern']}"
                  f"::{job['class']} failed; push blocked", file=sys.stderr)

    try:
        for job in jobs:
            pending[pool.submit(run_class, job["index"])] = job
        while pending:
            while True:
                try:
                    index, started = starts.get_nowait()
                except queue.Empty:
                    break
                running[index] = started
            done, _ = concurrent.futures.wait(
                pending, timeout=0.02, return_when=concurrent.futures.FIRST_COMPLETED)
            for future in done:
                collect_result(future)
            overdue = [index for index, started in running.items()
                       if index not in received and time.monotonic() - started > class_timeout]
            if overdue:
                print("pre-push: inconclusive: class deadline exceeded", file=sys.stderr)
                aborted = True
                break
    except BrokenProcessPool:
        print("pre-push: inconclusive: a test worker died", file=sys.stderr)
        aborted = True
    except KeyboardInterrupt:
        print("pre-push: inconclusive: test run interrupted", file=sys.stderr)
        aborted = True
    finally:
        if aborted:
            # A broken future may be visited before an already completed failure.
            for future in list(pending):
                if (future.done() and not future.cancelled()
                        and future.exception() is None):
                    collect_result(future)
            for job in jobs:
                if job["index"] not in received:
                    classes = ", ".join(sorted({test.__class__.__qualname__
                                                for test in SUITES[job["index"]]}))
                    print(f"  no result: {job['directory']}/{job['pattern']}::{classes}",
                          file=sys.stderr)
            print("pre-push: push blocked", file=sys.stderr)
            stop_workers(pool)
        else:
            pool.shutdown(wait=True)
        starts.close()
        starts.join_thread()
    if os.environ.get("MSTACK_TEST_IDS_FILE"):
        Path(os.environ["MSTACK_TEST_IDS_FILE"]).write_text("".join(i + "\n" for i in sorted(ids)))
    if os.environ.get("MSTACK_TEST_TIMINGS_FILE"):
        Path(os.environ["MSTACK_TEST_TIMINGS_FILE"]).write_text(json.dumps(timings, indent=2) + "\n")
    print(f"pre-push: {len(ids)} tests in {len(jobs)} class groups ({workers} workers); "
          f"{len(skipped)} skipped", file=sys.stderr)
    for test_id, reason in skipped:
        print(f"  skipped {test_id}: {reason}", file=sys.stderr)
    return 1 if failures or aborted else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
