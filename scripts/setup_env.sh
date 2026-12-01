#!/usr/bin/env bash
# Rebuild the environment and data in one command (MASTER_PROMPT C.6).
set -euo pipefail
cd "$(dirname "$0")/.."
python3 -m pip install -r requirements.txt
python3 scripts/get_data.py --datasets wheatG rice pine barley bean lentil soybean pig oyster  # maize excluded (prereg deviation 2)
python3 scripts/get_groups.py || echo "get_groups failed (group files are committed in data/groups/)"
