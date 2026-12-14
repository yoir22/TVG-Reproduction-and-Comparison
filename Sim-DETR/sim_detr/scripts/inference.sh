#!/usr/bin/env bash
# TVG reproduction: run relative to this project, with configurable paths.
set -eo pipefail
cd "$(dirname "$0")/../.."
if [[ $# -ne 2 || ! "$2" =~ ^(val|test)$ ]]; then
  echo "Usage: bash sim_detr/scripts/inference.sh CHECKPOINT {val|test}" >&2
  exit 2
fi
PYTHONPATH=".:${PYTHONPATH:-}" python sim_detr/inference.py \
  --resume "$1" --eval_split_name "$2" --eval_path "data/highlight_${2}_release.jsonl"
