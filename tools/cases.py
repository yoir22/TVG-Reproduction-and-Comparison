"""Compare top-1 predictions and draw four examples without copying video frames."""
import argparse
from collections import Counter
from pathlib import Path

from compare import read, ROOT

EXAMPLES = [4625, 5914, 5862, 10029]


def best_iou(window, truth):
    s, e = window[:2]
    scores = []
    for a, b in truth:
        intersection = max(0, min(e, b) - max(s, a))
        scores.append(intersection / ((b - a) + (e - s) - intersection))
    return max(scores)


def draw(gt, sim, vm, dest):
    lines = ['<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="620" viewBox="0 0 1000 620">',
             '<title>QVHighlights validation · Top-1 windows against annotated moments</title>',
             '<rect width="1000" height="620" fill="#ffffff"/>',
             '<g font-family="Arial, sans-serif" fill="#1b3044">']

    def label(x, y, text, size=15, bold=False, anchor="start"):
        weight = 700 if bold else 400
        lines.append(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" font-weight="{weight}">{text}</text>')

    label(26, 36, "Where do the predictions overlap?", 22, True)
    label(973, 36, "QVHighlights  /  validation", 15, anchor="end")
    for t in range(0, 151, 30):
        x = 196 + t * 4
        label(x, 71, f"{t}s", 14, anchor="middle")
        lines.append(f'<path d="M{x} 82V579" stroke="#e2e8ef" stroke-dasharray="4 4"/>')
    label(978, 71, "Windows (s)", 14, True, anchor="end")
    for i, q in enumerate(EXAMPLES):
        y = 97 + i * 122
        label(26, y, f"Query {q}", 15, True)
        tracks = [("Ground truth", gt[q]["relevant_windows"], "#388960"),
                  ("Sim-DETR", [sim[q]["pred_relevant_windows"][0][:2]], "#4878a8"),
                  ("VideoMind-2B", [vm[q]["pred_relevant_windows"][0][:2]], "#e69a47")]
        for j, (model, segments, color) in enumerate(tracks):
            row = y + j * 26 + 25
            label(26, row + 5, model)
            lines.append(f'<rect x="196" y="{row-7}" width="600" height="14" fill="#f1f4f8"/>')
            for left, right in segments:
                lines.append(f'<rect x="{196+left*4:g}" y="{row-7}" width="{4*(right-left):g}" height="14" fill="{color}"/>')
            label(978, row + 5, " · ".join(f"{a:g}–{b:g}" for a, b in segments), 14, anchor="end")
        lines.append(f'<path d="M26 {y+96}H978" stroke="#dae2ea"/>')
    label(26, 602, "Source: QVHighlights (Lei et al.)  ·  Selected windows and predictions  ·  CC BY-NC-SA 4.0", 13)
    lines.extend(["</g>", "</svg>"])
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(("\n".join(lines) + "\n").encode("utf-8"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--gt", type=Path, default=ROOT / "Sim-DETR/data/highlight_val_release.jsonl")
    parser.add_argument("--sim", type=Path, required=True)
    parser.add_argument("--vm", type=Path, default=ROOT / "VideoMind/outputs_2b/qvhighlights_submission/hl_val_submission.jsonl")
    parser.add_argument("--out", type=Path, default=ROOT / "visualizations/qualitative/recomputed.svg")
    args = parser.parse_args()
    gt, sim, vm = [read(path) for path in (args.gt, args.sim, args.vm)]
    if gt.keys() != sim.keys() or gt.keys() != vm.keys():
        raise ValueError("Mismatched query IDs")
    for threshold in (0.5, 0.7):
        counts = Counter(tuple(best_iou(m[q]["pred_relevant_windows"][0], row["relevant_windows"])
                               >= threshold for m in (sim, vm)) for q, row in gt.items())
        print("IoU", threshold, "both", counts[True, True], "Sim only", counts[True, False],
              "VideoMind only", counts[False, True], "neither", counts[False, False])
    draw(gt, sim, vm, args.out)


if __name__ == "__main__":
    main()
