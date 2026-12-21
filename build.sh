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
# Use the newest Python available; 3.10 is the minimum.
PYTHON=""
for candidate in python3.14 python3.13 python3.12 python3.11 python3.10 python3; do
  if command -v "$candidate" >/dev/null 2>&1 &&
     "$candidate" -c 'import sys; sys.exit(sys.version_info < (3, 10))' 2>/dev/null; then
    PYTHON="$candidate"; break
  fi
done
if [ -z "$PYTHON" ]; then
  echo "Python 3.10 or later is required (on macOS: brew install python@3.13)." >&2
  exit 1
fi
# Rebuild the virtual environment if it was made with an older Python.
if [ -x "$WORK/venv/bin/python" ] &&
   ! "$WORK/venv/bin/python" -c 'import sys; sys.exit(sys.version_info < (3, 10))' 2>/dev/null; then
  rm -rf "$WORK/venv"
fi
if [ ! -x "$WORK/venv/bin/python" ]; then
  "$PYTHON" -m venv "$WORK/venv"
fi
# Install or update dependencies whenever requirements.txt changes.
if ! cmp -s "$ROOT/requirements.txt" "$WORK/venv/requirements.installed"; then
  "$WORK/venv/bin/pip" -q install --disable-pip-version-check -r "$ROOT/requirements.txt"
  cp "$ROOT/requirements.txt" "$WORK/venv/requirements.installed"
fi
PY="$WORK/venv/bin/python -I"
$PY "$ROOT/tools/extract_pdf.py" "$PDF" "$WORK/guide.txt"
$PY "$ROOT/tools/parse_guide.py" "$WORK/guide.txt" "$WORK/endpoints.json"
VER=$($PY -c "import json,sys;print(json.load(open(sys.argv[1]))['guide_version'])" "$WORK/endpoints.json")
DATE=$($PY -c "import json,sys;print(json.load(open(sys.argv[1]))['guide_updated'])" "$WORK/endpoints.json")
$PY "$ROOT/tools/build_postman.py" "$WORK/endpoints.json" "$ROOT/postman" \
  --guide-version "$VER" --guide-date "$DATE" --source-name "$(basename "$PDF")"
$PY "$ROOT/tools/validate.py" "$ROOT/postman"
$PY "$ROOT/tools/make_banner.py" "$ROOT"/postman/*.postman_collection.json "$ROOT/docs/images/social-preview.png"
