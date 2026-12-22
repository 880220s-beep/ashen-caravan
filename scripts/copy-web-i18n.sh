#!/usr/bin/env bash
# 1.0.12: copy-web.sh (Korean, unchanged) + English page chosen by device language.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
bash "$ROOT/scripts/copy-web.sh"
python3 "$ROOT/scripts/i18n_build.py"
python3 "$ROOT/scripts/app_policy_patch.py"
