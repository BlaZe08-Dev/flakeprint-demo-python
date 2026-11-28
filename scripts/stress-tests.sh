#!/bin/sh
# Test command for the Flakeprint stress workflow. Each stress run gets a fresh copy of the
# repository on a bare runner, so this sets up its own venv before running pytest.
set -e
for p in python3 python; do
  if "$p" -c 'import sys; sys.exit(sys.version_info < (3, 10))' 2>/dev/null; then PY=$p; break; fi
done
[ -d .venv ] || "$PY" -m venv .venv
if [ -x .venv/bin/python ]; then VPY=.venv/bin/python; else VPY=.venv/Scripts/python; fi
"$VPY" -m pip install -q --disable-pip-version-check -r requirements-dev.txt
"$VPY" -m pytest --junitxml=reports/junit.xml
