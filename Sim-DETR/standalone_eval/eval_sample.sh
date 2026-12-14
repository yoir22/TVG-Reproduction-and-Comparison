#!/usr/bin/env bash
# TVG reproduction: evaluate a user-supplied file without bundling a submission.
set -eo pipefail
cd "$(dirname "$0")/.."
PYTHONPATH=".:${PYTHONPATH:-}" python standalone_eval/eval.py \
  --submission_path "${1:?Please supply a validation submission JSONL}" \
  --gt_path data/highlight_val_release.jsonl --save_path "${2:-val_metrics.json}"
