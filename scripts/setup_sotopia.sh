#!/usr/bin/env bash
# Step 1: branch, venv, install SOTOPIA, check import, create .env.
set -euo pipefail
cd "$(dirname "$0")/.."

# Branch (reuse if it exists)
git checkout -b feat/sotopia-setup 2>/dev/null || git checkout feat/sotopia-setup

# Pick a Python 3.10 through 3.12
PY=""
for c in python3.12 python3.11 python3.10 python3; do
  if command -v "$c" >/dev/null && "$c" -c 'import sys; sys.exit(0 if (3,10)<=sys.version_info<(3,13) else 1)'; then PY="$c"; break; fi
done
if [ -z "$PY" ]; then echo "Need Python 3.10 through 3.12 (try: brew install python@3.12)"; exit 1; fi
echo "Using $($PY --version)"

[ -d .venv ] || "$PY" -m venv .venv
source .venv/bin/activate
pip install --upgrade pip -q
pip install "sotopia==0.1.5" "litellm==1.80.0" "modal==1.7.0"
python -c "import sotopia; print('SOTOPIA OK:', sotopia.__file__)"

[ -f .env ] || cp .env.example .env
echo
echo "Done. Next: link Modal with .venv/bin/modal setup."
