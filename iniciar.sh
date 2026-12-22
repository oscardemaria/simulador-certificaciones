#!/usr/bin/env sh
# Linux (Ubuntu, RedHat/Rocky/Alma), WSL y macOS: actualiza desde el repo y abre el simulador.
cd "$(dirname "$0")" || exit 1
PY=""
for c in python3.13 python3.12 python3.11 python3.10 python3.9 python3.8 python3 python; do
  if command -v "$c" >/dev/null 2>&1 && "$c" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 8) else 1)' 2>/dev/null; then PY="$c"; break; fi
done
if [ -z "$PY" ]; then
  echo "Se necesita Python 3.8 o superior."
  echo "  Ubuntu/Debian: sudo apt install python3"
  echo "  RedHat/Rocky/Alma: sudo dnf install python3.11   (en RHEL 8 el python3 por defecto es 3.6)"
  echo "  macOS: xcode-select --install   o   brew install python"
  exit 1
fi
"$PY" actualizar.py --silencioso
exec "$PY" server.py --abrir "$@"
