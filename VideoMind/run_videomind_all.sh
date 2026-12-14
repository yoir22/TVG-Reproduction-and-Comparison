#!/bin/bash
set -o pipefail
# TVG reproduction: activate your environment before launching this script.
cd "$(dirname "$0")" || exit 1
export CUDA_VISIBLE_DEVICES="${CUDA_VISIBLE_DEVICES-0}"
export PYTHONPATH="$PWD:${PYTHONPATH:-}"
export PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True

run_chunk() {
  local chunks="$1" idx="$2" dir file expected status log attempt
  if [ "$idx" -ge "$total" ]; then return 0; fi
  expected=$(( (total - 1 - idx) / chunks + 1 ))
  if [ "$chunks" -eq 50 ]; then
    dir="outputs_2b/qvhighlights_${split}_chunks"
  else
    dir="outputs_2b/qvhighlights_${split}_recovery/chunks_${chunks}"
  fi
  mkdir -p "$dir" || return 1
  file="$dir/output_${idx}.jsonl"
  log="$dir/output_${idx}.log"
  if [ -f "$file" ] && [ "$(wc -l < "$file")" -eq "$expected" ]; then
    echo "Reuse $split: chunks=$chunks index=$idx ($expected queries)"
    selected_files+=("$file")
    return 0
  fi
  for attempt in 1 2; do
    echo "Run $split: chunks=$chunks index=$idx ($expected queries)"
    python -u videomind/eval/infer_qvhighlights.py \
      --dataset qvhighlights --split "$infer_split" \
      --model_gnd_path model_zoo/VideoMind-2B-FT-QVHighlights \
      --pred_path "$dir" --chunk "$chunks" --index "$idx" > "$log" 2>&1
    status=$?
    if [ "$status" -eq 0 ] && [ -f "$file" ] &&
       [ "$(wc -l < "$file")" -eq "$expected" ]; then
      selected_files+=("$file")
      echo "Saved $file"
      return 0
    fi
    if ! grep -Eq 'CUDA out of memory|torch.OutOfMemoryError' "$log"; then
      echo "Non-OOM error: $log"
      tail -n 20 "$log"
      return 1
    fi
    if [ "$expected" -gt 1 ]; then
      echo "OOM: splitting batch"
      sleep 5
      run_chunk "$((chunks * 2))" "$idx" || return 1
      run_chunk "$((chunks * 2))" "$((idx + chunks))" || return 1
      return 0
    fi
    echo "Single-query OOM, attempt $attempt; log: $log"
    sleep 10
  done
  return 1
}

mkdir -p outputs_2b/qvhighlights_submission || exit 1

case "${1:-all}" in
  all) splits=(val test) ;;
  val) splits=(val) ;;
  test) splits=(test) ;;
  *) echo "Usage: bash run_videomind_all.sh [val|test|all]" >&2; exit 2 ;;
esac
for split in "${splits[@]}"; do
  if [ "$split" = val ]; then
    total=1550
    infer_split=valid
  else
    total=1542
    infer_split=test
  fi
  selected_files=()
  for idx in $(seq 0 49); do
    if ! run_chunk 50 "$idx"; then
      echo "FAILED: $split index=$idx. Completed files retained; rerun this script to resume."
      exit 1
    fi
  done
  destination="outputs_2b/qvhighlights_submission/hl_${split}_submission.jsonl"
  cat "${selected_files[@]}" > "${destination}.tmp" || exit 1

  # Validate full coverage, uniqueness, video IDs and numerical predictions.
  # Inline Python is used only for JSON validation; no .py file is created.
  python - "$split" "${destination}.tmp" <<'PY' || exit 1
import json
import math
import sys
from pathlib import Path
split, path = sys.argv[1:]
def read(path):
    with open(path, encoding='utf-8') as f:
        return [json.loads(line) for line in f if line.strip()]
annotations = read(f'data/qvhighlights/highlight_{split}_release.jsonl')
predictions = read(path)
expected = {row['qid']: row for row in annotations}
assert len(predictions) == len(annotations), 'Wrong number of predictions'
qids = [row['qid'] for row in predictions]
assert len(set(qids)) == len(qids), 'Duplicate qids'
assert set(qids) == set(expected), 'Missing or unexpected qids'
for row in predictions:
    assert row['vid'] == expected[row['qid']]['vid'], 'Video ID mismatch'
    assert row['pred_relevant_windows'], 'Empty predictions'
    for window in row['pred_relevant_windows']:
        assert len(window) == 3 and all(math.isfinite(v) for v in window)
        assert window[0] <= window[1], 'Reversed boundaries'
print(f'{split}: validated {len(predictions)} unique queries', flush=True)
PY
  mv "${destination}.tmp" "$destination" || exit 1
  if [ "$split" = val ]; then
    python videomind/eval/eval_qvhighlights.py "$destination" \
      --anno_path data/qvhighlights/highlight_val_release.jsonl \
      > outputs_2b/qvhighlights_submission/evaluation_val.log 2>&1 || {
        echo "Validation evaluation failed; inspect evaluation_val.log"
        exit 1
      }
  fi
done

date > "outputs_2b/qvhighlights_submission/COMPLETE_${1:-all}.txt" || exit 1
echo "Completed and verified: ${splits[*]}"
