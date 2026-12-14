"""Score two QVHighlights submissions with the same moment-retrieval evaluator."""
import argparse
import csv
import json
import math
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "Sim-DETR"))
from standalone_eval.eval import compute_mr_ap, compute_mr_r1, get_data_by_range


def read(path):
    rows = {}
    with path.open(encoding="utf-8-sig") as f:
        for line in f:
            if not line.strip():
                continue
            row = json.loads(line)
            qid = row["qid"]
            if qid in rows:
                raise ValueError(f"{path}: repeated qid {qid}")
            rows[qid] = row
    if not rows:
        raise ValueError(f"{path}: no rows")
    return rows


def evaluate(name, path, truth):
    rows = read(path)
    if rows.keys() != truth.keys():
        raise ValueError(f"{path}: query IDs differ from annotations")
    for qid, row in rows.items():
        windows = row["pred_relevant_windows"]
        if row["vid"] != truth[qid]["vid"] or not windows:
            raise ValueError(f"{path}: video mismatch or empty predictions for {qid}")
        for start, end, score in windows:
            if start > end or not all(map(math.isfinite, [start, end, score])):
                raise ValueError(f"{path}: invalid window for {qid}")
    gt = list(truth.values())
    pred = [rows[qid] for qid in truth]
    recall = compute_mr_r1(pred, gt, iou_thds=[0.5, 0.7])
    ap = compute_mr_ap(pred, gt, num_workers=1)
    result = {"model": name, "queries": len(gt), "R1@0.5": recall["0.5"],
              "R1@0.7": recall["0.7"], "mAP@0.5": ap["0.5"],
              "mAP@0.75": ap["0.75"], "mAP": ap["average"]}
    for label, span in [("short", (0, 10)), ("middle", (10, 30)), ("long", (30, 150))]:
        sub, ref = get_data_by_range(pred, gt, span)
        result[label + "_mAP"] = compute_mr_ap(sub, ref, num_workers=1)["average"] if ref else None
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--gt", type=Path, default=ROOT / "Sim-DETR/data/highlight_val_release.jsonl")
    parser.add_argument("--sim", type=Path, required=True)
    parser.add_argument("--vm", type=Path, default=ROOT / "VideoMind/outputs_2b/qvhighlights_submission/hl_val_submission.jsonl")
    parser.add_argument("--out", type=Path, default=ROOT / "results/recomputed.csv")
    args = parser.parse_args()
    truth = read(args.gt)
    if len(truth) != 1550:
        raise ValueError("Expected the complete QVHighlights validation set (1550 queries)")
    results = [evaluate("Sim-DETR", args.sim, truth), evaluate("VideoMind-2B", args.vm, truth)]
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=results[0].keys(), lineterminator="\n")
        writer.writeheader()
        for row in results:
            writer.writerow({k: f"{v:.2f}" if isinstance(v, float) else v for k, v in row.items()})
            print(row)


if __name__ == "__main__":
    main()
