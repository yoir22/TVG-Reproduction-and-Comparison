# 复现步骤

先按[环境与文件准备](environment.md)下载输入。以下每个命令块均从仓库根目录开始，默认选用第 0 块可见 GPU。已有模型预测的读者可以直接从第 3 节开始。

## 1. Sim-DETR 训练与推理

```bash
conda activate tvg-sim
# 特征放在默认位置时无需设置此变量
# export QV_FEATURE_ROOT=/path/to/qvhighlights_feature
bash Sim-DETR/sim_detr/scripts/train.sh
```

| 参数 | 设置 |
|---|---|
| 随机种子 / 训练轮数 / 批量大小 | 2017 / 200 / 32 |
| 学习率 / 衰减轮次 / 权重衰减 | 0.0001 / 100 / 0.0001 |
| 编码器层数 / 解码器层数 / 查询数 | 2 / 4 / 10 |
| 视频维度 / 文本维度 | 5376，另加 2 维时间特征 / 2048 |
| VTC / CTC / 分类损失权重 | 0.3 / 0.5 / 4 |
| 掩码匹配代价 / 中间层掩码损失权重 | 6 / 每层 6 |

训练输出位于 `Sim-DETR/test_sim_detr/hl-video_tef-exp-<时间戳>/`，其中 `model_best.ckpt` 由验证 mAP 选择。复现记录包含 200 轮训练，最佳检查点的零基 epoch 索引为 114。重新训练可能得到不同的最佳轮次。

将下方 `<run>` 替换为实际目录名。推理脚本在 Sim-DETR 目录内解析相对路径，因此这里传入绝对路径。保持训练生成的 `opt.json` 与权重同目录。

```bash
conda activate tvg-sim
export SIM_RUN="$PWD/Sim-DETR/test_sim_detr/<run>"
bash Sim-DETR/sim_detr/scripts/inference.sh "$SIM_RUN/model_best.ckpt" val
# 如已准备测试特征，可另行生成测试预测
# bash Sim-DETR/sim_detr/scripts/inference.sh "$SIM_RUN/model_best.ckpt" test
```

## 2. VideoMind-2B 推理

```bash
conda activate tvg-vm
CUDA_VISIBLE_DEVICES=0 bash VideoMind/run_videomind_all.sh val
```

脚本将验证集按索引交错分为 50 份，保留已完成的分块，遇到显存不足时细分未完成的块。合并时检查查询 ID、视频 ID、边界顺序和数值有效性。中断后可使用相同命令继续。若更换模型或输入，请先另存原输出目录，避免混用历史预测。

`val` 生成并评测验证结果，`test` 只生成测试预测，`all` 依次执行两者。验证输出为 `VideoMind/outputs_2b/qvhighlights_submission/hl_val_submission.jsonl`。本项目使用公开的微调版 Grounder，未复现所有角色的训练。

## 3. 用同一评测程序复算

```bash
conda activate tvg-sim
export SIM_VAL="$PWD/Sim-DETR/test_sim_detr/<run>/hl_val_submission.jsonl"
python tools/compare.py --sim "$SIM_VAL"
python tools/cases.py --sim "$SIM_VAL"
```

两个命令都接受 `--gt` 和 `--vm` 覆盖默认标注、VideoMind 验证预测路径。使用 `--out` 指定输出。首个命令生成 `results/recomputed.csv`，第二个命令打印两个阈值的共同命中与单独命中数，并在 `visualizations/qualitative/recomputed.svg` 绘制四个固定示例。发布值见 [metrics.csv](../results/metrics.csv) 和[对比分析](../results/comparison.md)。

如需在本地重绘带视频画面的案例，安装可选依赖后执行下列命令。请仅使用有权访问的视频。生成文件保存在已被 Git 忽略的 `visualizations/local_frames/`。

```bash
python -m pip install matplotlib pillow
python tools/draw_frames.py --sim "$SIM_VAL"
```

## 4. 与上游版本的差异

- [Sim-DETR](https://github.com/SooLab/Sim-DETR/tree/1965e994bd4ef486c2a9b137ef4b0b57837330c3) 保留模型、匹配器、损失和训练配置。修正 argparse 帮助中的百分号及推理入口，使用可配置的特征目录，脚本支持带空格的路径。TVSum 示例入口同步指向本地包，本项目未评测该数据集。
- [VideoMind](https://github.com/yeliudev/VideoMind/tree/6721d2564eeb9ea8ab6c0ab8eaa39bd231ee8927) 保留模型与推理源码。加入可续跑的 QVHighlights 分块脚本，环境由调用者激活，运行结束后返回终端。
- 汇总脚本统一使用 Sim-DETR 自带的时间定位评测函数，单进程计算以方便本地复算。仅对比两边共同报告的时间定位指标。
