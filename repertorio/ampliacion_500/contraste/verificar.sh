#!/usr/bin/env bash
set -euo pipefail

contraste_dir="$(cd "$(dirname "$0")" && pwd)"
lean_bin="${LEAN_BIN:-lean}"
salida="${1:?Indique un directorio nuevo para la ejecución}"
mkdir "$salida"
salida="$(cd "$salida" && pwd)"

{
    "$lean_bin" --version
    python3 "$contraste_dir/extraer_hechos.py" "$salida"
    (
        cd "$salida"
        "$lean_bin" -o Hechos.olean Hechos.lean
        LEAN_PATH="$salida${LEAN_PATH:+:$LEAN_PATH}" "$lean_bin" "$contraste_dir/Contraste.lean"
    )
} 2>&1 | tee "$salida/verificacion.log"
