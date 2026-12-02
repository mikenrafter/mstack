#!/usr/bin/env bash
exec nix shell --impure --expr 'let p = (builtins.getFlake "nixpkgs").legacyPackages.${builtins.currentSystem}; in p.python3.withPackages (ps: [ps.mcp])' -c python "$(dirname "$0")/server.py"
