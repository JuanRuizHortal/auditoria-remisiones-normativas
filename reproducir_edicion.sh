#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
case "${1:-}" in
  "") ;;
  --lean) ;;
  *) printf 'Uso: bash reproducir_edicion.sh [--lean]\n' >&2; exit 2 ;;
esac
export PYTHONUTF8=1
export PYTHONDONTWRITEBYTECODE=1
sha256sum --quiet -c ARCHIVOS.sha256
python3 ampliacion/revisar_corpus.py
python3 ampliacion/cotejo_estructural.py
python3 ampliacion/cambios_apartados.py
python3 ampliacion/segunda_revision.py
sha256sum --quiet -c RESULTADOS.sha256
if [[ "${1:-}" == "--lean" ]]; then
  bash verificar.sh
fi
printf 'Edición reproducida correctamente.\n'
