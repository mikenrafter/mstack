"""Run Python CLI logic without paying for a new interpreter for every assertion.

Use subprocess.run for process isolation, concurrent calls, signals and launcher
coverage. This driver deliberately supports only captured, synchronous calls.
"""
import contextlib
import functools
import importlib.machinery
import importlib.util
import io
import os
from pathlib import Path
import subprocess
import sys
import signal
import threading
import time
from unittest import mock


@functools.lru_cache(maxsize=None)
def load_script(path):
    path = Path(path).resolve()
    name = "_cli_test_" + path.name.replace("-", "_").replace(".", "_")
    loader = importlib.machinery.SourceFileLoader(name, str(path))
    spec = importlib.util.spec_from_loader(name, loader)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    loader.exec_module(module)
    return module

def cache_argparse_translations():
    """Reuse actual gettext templates until the language environment changes.

    argparse asks gettext to find the same locale catalog for every parser,
    subparser and repeated option. A CLI suite creates thousands of parsers;
    catalog discovery is unchanged within each language environment fixture.
    """
    import argparse
    if getattr(argparse._, "_mstack_cached", False):
        return
    translate = argparse._

    @functools.lru_cache(maxsize=None)
    def cached(message, language):
        return translate(message)

    def template(message):
        language = tuple(os.environ.get(name) for name in
                         ("LANGUAGE", "LC_ALL", "LC_MESSAGES", "LANG"))
        return cached(message, language)

    template._mstack_cached = True
    argparse._ = template


cache_argparse_translations()


@contextlib.contextmanager
def deadline(command, timeout):
    if timeout is None:
        yield
        return
    if threading.current_thread() is not threading.main_thread():
        raise RuntimeError("in-process CLI deadlines require the worker's main thread")
    previous_handler = signal.getsignal(signal.SIGALRM)
    previous_timer = signal.getitimer(signal.ITIMER_REAL)
    started = time.monotonic()

    def expired(signum, frame):
        raise subprocess.TimeoutExpired(command, timeout)

    signal.signal(signal.SIGALRM, expired)
    delay = min(timeout, previous_timer[0]) if previous_timer[0] else timeout
    signal.setitimer(signal.ITIMER_REAL, max(delay, 0.000001))
    try:
        yield
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, previous_handler)
        if previous_timer[0]:
            remaining = max(0.000001, previous_timer[0] - (time.monotonic() - started))
            signal.setitimer(signal.ITIMER_REAL, remaining, previous_timer[1])


def run_cli(command, *, env=None, cwd=None, input=None, text=False,
            encoding=None, capture_output=True, check=False, timeout=None):
    """Capture main's streams and SystemExit using subprocess.CompletedProcess.

    main() reads the patched sys.argv. The one older main taking the complete
    argv vector is selected explicitly for ui-brief-check below.
    Deadlines interrupt the worker's main thread and restore its previous timer.
    """
    args = list(map(str, command))
    if args[0] == sys.executable or Path(args[0]).name.startswith("python"):
        script_index = 1
        while args[script_index].startswith("-"):
            script_index += 1
    else:
        script_index = 0
    script = Path(args[script_index]).resolve()
    argv = args[script_index:]
    codec = encoding or "utf-8"
    out_bytes, err_bytes = io.BytesIO(), io.BytesIO()
    stdout = io.TextIOWrapper(out_bytes, encoding=codec, write_through=True)
    stderr = io.TextIOWrapper(err_bytes, encoding=codec, write_through=True)
    stdin = io.TextIOWrapper(io.BytesIO(
        input.encode(codec) if isinstance(input, str) else input or b""), encoding=codec)
    with contextlib.ExitStack() as stack:
        stack.enter_context(deadline(command, timeout))
        stack.enter_context(mock.patch.object(sys, "argv", argv))
        stack.enter_context(mock.patch.object(sys, "stdin", stdin))
        stack.enter_context(contextlib.redirect_stdout(stdout))
        stack.enter_context(contextlib.redirect_stderr(stderr))
        if env is not None:
            stack.enter_context(mock.patch.dict(os.environ, env, clear=True))
        if cwd is not None:
            stack.enter_context(contextlib.chdir(cwd))
        module = load_script(script.with_name("copy_lint.py") if script.name == "copy-lint" else script)
        # A fresh CLI process emits its first sync warning on every invocation.
        if hasattr(module, "_t3_warned"):
            module._t3_warned = False
        try:
            code = module.main(argv) if script.name == "ui-brief-check" else module.main()
        except SystemExit as error:
            code = error.code
            if code is not None and not isinstance(code, int):
                print(code, file=sys.stderr)
                code = 1
    result = subprocess.CompletedProcess(command, code or 0, out_bytes.getvalue(), err_bytes.getvalue())
    if text or encoding:
        result.stdout = result.stdout.decode(codec)
        result.stderr = result.stderr.decode(codec)
    if check:
        result.check_returncode()
    return result
