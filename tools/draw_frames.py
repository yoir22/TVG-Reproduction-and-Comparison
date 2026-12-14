import argparse
import io
import json
import subprocess
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
VM = ROOT / 'VideoMind'
SIM = ROOT / 'Sim-DETR'
OUT = ROOT / 'visualizations' / 'local_frames'
CASES = [
    (4625, [10, 28, 36, 44, 54, 64, 85, 120]),
    (5914, [25, 52, 70, 90, 98, 108, 118, 140]),
    (5862, [4, 12, 22, 36, 40, 60, 64, 95]),
    (10029, [40, 76, 88, 100, 110, 116, 122, 140]),
]


def load(path):
    with path.open(encoding='utf-8') as handle:
        return {r['qid']: r for r in (json.loads(l) for l in handle if l.strip())}


def frame(path, second):
    result = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(second),
                             '-i', str(path), '-frames:v', '1',
                             '-vf', 'scale=480:-1', '-f', 'image2pipe',
                             '-vcodec', 'png', '-'], capture_output=True, check=True)
    return Image.open(io.BytesIO(result.stdout)).convert('RGB')


def top1(row):
    return row['pred_relevant_windows'][0][:2]


def best_iou(pred, windows):
    scores = []
    for start, end in windows:
        intersection = max(0, min(pred[1], end) - max(pred[0], start))
        union = pred[1] - pred[0] + end - start - intersection
        scores.append(intersection / union if union else 0)
    return max(scores)


def main():
    parser = argparse.ArgumentParser(description="Draw four cases with locally provided clips")
    parser.add_argument("--sim", type=Path, required=True)
    parser.add_argument("--gt", type=Path, default=SIM / "data/highlight_val_release.jsonl")
    parser.add_argument("--vm", type=Path, default=VM / "outputs_2b/qvhighlights_submission/hl_val_submission.jsonl")
    parser.add_argument("--videos", type=Path, default=VM / "data/qvhighlights/videos_3fps_480_noaudio")
    args = parser.parse_args()
    OUT.mkdir(exist_ok=True, parents=True)
    annotations, sim, vm = (load(p) for p in (args.gt, args.sim, args.vm))
    plt.rcParams.update({'font.family': 'DejaVu Serif', 'font.size': 10,
                         'pdf.fonttype': 42, 'svg.fonttype': 'path'})
    images = {}
    contact, axes = plt.subplots(4, 8, figsize=(20, 7))
    for row_idx, (qid, times) in enumerate(CASES):
        anno = annotations[qid]
        path = args.videos / (anno['vid'] + '.mp4')
        probe = subprocess.run(['ffprobe', '-v', 'error', '-show_entries',
                                'format=duration', '-of', 'default=nw=1:nk=1',
                                str(path)], capture_output=True, text=True, check=True)
        print(qid, 'duration', probe.stdout.strip(), flush=True)
        images[qid] = [frame(path, t) for t in times]
        for ax, image, t in zip(axes[row_idx], images[qid], times):
            ax.imshow(image); ax.set_title(f'q{qid}, {t}s', fontsize=9); ax.axis('off')
    contact.tight_layout()
    contact.savefig(OUT / 'contact_sheet.jpg', dpi=130)
    plt.close(contact)

    fig = plt.figure(figsize=(14, 14))
    outer = fig.add_gridspec(4, 1, hspace=.35)
    metadata = []
    for number, ((qid, times), label) in enumerate(zip(CASES, labels)):
        anno = annotations[qid]
        sp, vp = top1(sim[qid]), top1(vm[qid])
        gt = anno['relevant_windows']
        grid = outer[number].subgridspec(3, 8, height_ratios=[.35, 1, 1.3], hspace=.12, wspace=.06)
        title = fig.add_subplot(grid[0, :]); title.axis('off')
        title.text(0, .75, f'({chr(97+number)}) Query ID: {qid}', fontsize=11, weight='bold')
        title.text(0, .05, 'Query: ' + anno['query'], fontsize=10)
        title.text(1, .75, 'Selected frames (nonuniform sampling)', ha='right', fontsize=9, color='0.35')
        for col, (image, t) in enumerate(zip(images[qid], times)):
            ax = fig.add_subplot(grid[1, col]); ax.imshow(image); ax.axis('off')
            ax.text(.97, .03, f'{t}s', transform=ax.transAxes, ha='right', va='bottom',
                    color='white', fontsize=9, bbox=dict(facecolor='black', alpha=.65, pad=1))
        ax = fig.add_subplot(grid[2, :])
        ax.set_xlim(0, anno['duration']); ax.set_ylim(-.65, 2.65)
        for y, windows, color in [(2, gt, '#439568'), (1, [sp], '#4878A8'), (0, [vp], '#E69A47')]:
            for start, end in windows:
                ax.broken_barh([(start, end-start)], (y-.2, .4), facecolors=color)
                ax.text((start+end)/2, y+.26, f'[{start:g}, {end:g}]', ha='center', fontsize=8)
        ax.set_yticks([2, 1, 0]); ax.set_yticklabels(['Ground truth',
            f'Sim-DETR (IoU={best_iou(sp,gt):.2f})',
            f'VideoMind-2B (IoU={best_iou(vp,gt):.2f})'])
        ax.set_xticks([0, 30, 60, 90, 120, 150])
        ax.set_xlabel('Time (s)', fontsize=9, labelpad=2)
        ax.tick_params(axis='both', labelsize=9)
        ax.grid(axis='x', alpha=.18); ax.set_axisbelow(True)
        for side in ('top', 'right', 'left'): ax.spines[side].set_visible(False)
        ax.tick_params(axis='y', length=0)
        metadata.append(dict(qid=qid, query=anno['query'], vid=anno['vid'],
                             ground_truth=gt, sim_top1=sp, vm_top1=vp, frame_times=times))
    fig.subplots_adjust(left=.20, right=.99, top=.985, bottom=.035)
    for ext in ('png', 'pdf', 'svg'):
        fig.savefig(OUT / ('grounding_cases.' + ext), dpi=400, bbox_inches='tight')
    (OUT/'cases.json').write_text(json.dumps(metadata, indent=2), encoding='utf-8')
    print('Saved to', OUT)


if __name__ == '__main__':
    main()
