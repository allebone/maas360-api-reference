#!/usr/bin/env bash
# Rebuild the Postman collection from a MaaS360 Web Services reference-guide PDF.
#
#   ./build.sh <guide.pdf>    -> postman/  (then runs the same validation as CI)
#
# Version and "Updated" date are read from the PDF's cover page.
set -euo pipefail
PDF="${1:?usage: ./build.sh <reference-guide.pdf>}"
ROOT="$(cd "$(dirname "$0")" && pwd)"
WORK="$ROOT/.build"
mkdir -p "$WORK"
# Use the newest Python available (3.9 is the minimum).
PYTHON=python3
for candidate in python3.14 python3.13 python3.12 python3.11 python3.10; do
  if command -v "$candidate" >/dev/null 2>&1; then PYTHON="$candidate"; break; fi
done
if [ ! -x "$WORK/venv/bin/python" ]; then
  "$PYTHON" -m venv "$WORK/venv"
  "$WORK/venv/bin/pip" -q install -r "$ROOT/requirements.txt"
fi
PY="$WORK/venv/bin/python -I"
$PY "$ROOT/tools/extract_pdf.py" "$PDF" "$WORK/guide.txt"
$PY "$ROOT/tools/parse_guide.py" "$WORK/guide.txt" "$WORK/endpoints.json"
VER=$($PY -c "import json,sys;print(json.load(open(sys.argv[1]))['guide_version'])" "$WORK/endpoints.json")
DATE=$($PY -c "import json,sys;print(json.load(open(sys.argv[1]))['guide_updated'])" "$WORK/endpoints.json")
$PY "$ROOT/tools/build_postman.py" "$WORK/endpoints.json" "$ROOT/postman" \
  --guide-version "$VER" --guide-date "$DATE" --source-name "$(basename "$PDF")"
$PY "$ROOT/tools/validate.py" "$ROOT/postman"
