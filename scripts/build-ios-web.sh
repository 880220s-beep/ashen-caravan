#!/usr/bin/env bash
# Build www/ for iOS: runs the unchanged Android i18n web build, then applies iOS-only runtime-gated patches.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
bash "$ROOT/scripts/copy-web-i18n.sh"
python3 "$ROOT/scripts/ios_web_patch.py"
echo "Built iOS web bundle in $ROOT/www"
