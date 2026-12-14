# 时序视频定位（TVG）的复现与对比

> **学术声明**　本仓库是面向学习与研究的非官方复现项目。Sim-DETR 和 VideoMind 的模型与原始代码由各自团队开发，相关权利归原权利人所有。这里的复现工作包括环境与脚本适配、实验复现、统一评测和可视化分析。各子项目沿用原许可证，详见[第三方声明](THIRD_PARTY_NOTICES.md)。

给定一段视频和一句自然语言描述，模型能否找出描述对应的起止时间？本项目在 **QVHighlights 验证集的 1,550 条查询**上，对比了 [Sim-DETR](Sim-DETR/) 和 [VideoMind-2B](VideoMind/) 的时间定位结果。两个模型使用同一套评测代码。

[环境配置](docs/environment.md) · [复现步骤](docs/reproduction.md) · [指标 CSV](results/metrics.csv) · [逐查询对比](results/comparison.md) · [来源与许可](THIRD_PARTY_NOTICES.md)

## 验证集结果

| 模型 | 实验方式 | R1@0.5 | R1@0.7 | mAP@0.5 | mAP@0.75 | mAP |
|---|---|---:|---:|---:|---:|---:|
| Sim-DETR | 训练 200 轮，按验证集 mAP 选取最佳权重 | 68.00 | 54.71 | 69.29 | 51.56 | 49.71 |
| VideoMind-2B | 使用 QVHighlights 微调版的公开权重推理 | **75.35** | **59.48** | **74.19** | **55.11** | **51.68** |

所有数值均为百分数。在这次验证中，VideoMind-2B 的整体 mAP 高出 **1.97 个百分点**。按标注片段时长分组后，Sim-DETR 在不超过 10 秒的短片段上高出 **1.89 个百分点**。两者的输入、预训练数据和训练方式不同，不能将差异单独归因于某个模块。

![按标注片段时长统计的 mAP，Sim-DETR 在短片段领先，VideoMind-2B 在中长片段领先](visualizations/quantitative/duration-map.png)

## 两个模型分别做了什么

- **Sim-DETR** 使用 SlowFast 和 CLIP 预提取特征，通过解码器中的查询间竞争和查询到视频帧的对齐来定位片段。这里保留完整模型及训练配置。
- **VideoMind-2B** 使用 Qwen2-VL 和针对 QVHighlights 微调的定位模型。这里运行的是 [Grounder 推理入口](VideoMind/videomind/eval/infer_qvhighlights.py)，没有重新训练整个多角色系统。

## 从单条查询观察差异

在 qid 5914 中，VideoMind-2B 预测了正确的 92–114 秒，Sim-DETR 的预测提前到了 50–78 秒。qid 5862 有三个短片段，Sim-DETR 的首选窗口与其中一段完全重合。

![四条查询的标注、Sim-DETR 和 VideoMind-2B 首选时间窗对比](visualizations/qualitative/windows.svg)

[时间轴图](visualizations/qualitative/windows.svg)依据 [QVHighlights](https://github.com/jayleicn/moment_detr) 的四个示例绘制，按 [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/) 共享。样例为人工选取，各种命中情况的整体比例见[对比分析](results/comparison.md)。

## 如何复现

1. 按[环境配置](docs/environment.md)分别创建两个环境，下载标注、特征、视频和所需权重。
2. 依次运行 [Sim-DETR 训练脚本](Sim-DETR/sim_detr/scripts/train.sh)和 [VideoMind 分块推理脚本](VideoMind/run_videomind_all.sh)。已有两份预测时可以跳过这一步。
3. 在仓库根目录运行下列命令。将 `SIM_VAL` 设为本地 Sim-DETR 验证集预测文件的路径，其他文件默认按[复现步骤](docs/reproduction.md)放置。

```bash
conda activate tvg-sim
export SIM_VAL="Sim-DETR/test_sim_detr/<run>/hl_val_submission.jsonl"
python tools/compare.py --sim "$SIM_VAL"
python tools/cases.py --sim "$SIM_VAL"
```

复算输出保存在 `results/recomputed.csv` 和 `visualizations/qualitative/recomputed.svg`，可与本仓库发布的结果直接对照。仓库不包含数据集、训练日志、逐条预测或模型权重。

## 来源与致谢

原论文、代码和数据集的出处如下。引用模型方法或数据集时，请引用相应的原始工作。

- Tang 等，[Sim-DETR: Unlock DETR for Temporal Sentence Grounding](https://arxiv.org/abs/2509.23867)，ICCV 2025。[原仓库](https://github.com/SooLab/Sim-DETR) · [MIT 许可](Sim-DETR/LICENSE)
- Liu 等，[VideoMind: A Chain-of-LoRA Agent for Temporal-Grounded Video Reasoning](https://arxiv.org/abs/2503.13444)，ICLR 2026。[原仓库](https://github.com/yeliudev/VideoMind) · [BSD-3-Clause 许可](VideoMind/LICENSE)
- Lei 等，[QVHighlights 与 Moment-DETR](https://github.com/jayleicn/moment_detr)，NeurIPS 2021。

各子项目保留原有许可和引用信息。使用代码、图表或数据时请查阅[第三方声明](THIRD_PARTY_NOTICES.md)。
