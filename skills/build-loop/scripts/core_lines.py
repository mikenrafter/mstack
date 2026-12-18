#!/usr/bin/env -S python3 -I
"""Compatibility entry point for checkset core-lines."""
import os
import shutil
import sys

command = shutil.which("checkset")
if command is None:
    print("checkset is missing; install checkset and put it on PATH", file=sys.stderr)
    sys.exit(2)
os.execv(command, [command, "core-lines", *sys.argv[1:]])
