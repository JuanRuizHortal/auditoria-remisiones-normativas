#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
lean_bin="${LEAN_BIN:-lean}"
python3 auditar.py
mkdir -p .build
"$lean_bin" --version
"$lean_bin" -o .build/Auditoria.olean Auditoria.lean
LEAN_PATH="$PWD/.build${LEAN_PATH:+:$LEAN_PATH}" "$lean_bin" Comprobaciones.lean
