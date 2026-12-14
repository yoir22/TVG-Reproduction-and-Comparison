# 环境与文件准备

本文假设使用 Linux、Bash 和 NVIDIA GPU，从仓库根目录开始。建议两个模型分别创建环境，避免 PyTorch 和 NumPy 版本互相覆盖。

```bash
git clone https://github.com/yoir22/TVG-Reproduction-and-Comparison.git
cd TVG-Reproduction-and-Comparison
```

## Sim-DETR

以下版本来自本地加载权重和前向、反向检查所用的环境，供复现参考。原始训练服务器没有随实验保存完整的软件清单。

```bash
conda create -n tvg-sim python=3.8 -y
conda activate tvg-sim
python -m pip install -r Sim-DETR/requirements.txt
python -c "import torch, torchvision; print(torch.__version__, torch.cuda.is_available())"
```

这套依赖覆盖 QVHighlights 训练、推理和本仓库的两份评测脚本。训练和模型推理需要 CUDA。已有预测时，运行 `tools/compare.py` 只需要 NumPy、scikit-learn 及其依赖。

从 [Sim-DETR 的 data 目录](https://github.com/SooLab/Sim-DETR/tree/main/data) 获取标注，从[上游特征链接](https://drive.google.com/drive/folders/1rRVID6OO5arVR1vL5SP5fcCFAJ35B-IK?usp=sharing)获取预提取特征。保留子目录名称，数据加载器通过名称区分特征格式。

```text
Sim-DETR/data/
├── highlight_train_release.jsonl
├── highlight_val_release.jsonl
├── highlight_test_release.jsonl
└── qvhighlights_feature/
    ├── slowfast_features/   # <vid>.npz，键 features
    ├── clip_b32_vid_k4/     # <vid>.npy
    └── clip_b32_txt_k4/     # <qid>.npy
```

特征也可放在外部磁盘。训练前将 `QV_FEATURE_ROOT` 设为同时包含三个特征子目录的绝对路径。检查点同目录的 `opt.json` 会保存训练时的路径，移动数据后推理前需核对其中的 `v_feat_dirs` 和 `t_feat_dir`。

## VideoMind-2B

按[上游环境说明](../VideoMind/docs/TRAIN.md)创建独立环境。原项目使用 Python 3.11、PyTorch 2.4.0、Transformers 4.45.2 和 NNCore 0.4.5。安装前按本机驱动检查 CUDA 支持。

```bash
conda create -n tvg-vm python=3.11 -y
conda activate tvg-vm
python -m pip install -r VideoMind/requirements.txt
```

下载 [Qwen2-VL-2B-Instruct](https://huggingface.co/Qwen/Qwen2-VL-2B-Instruct)、[VideoMind-2B-FT-QVHighlights](https://huggingface.co/yeliudev/VideoMind-2B-FT-QVHighlights) 和 [QVHighlights 视频与标注](https://huggingface.co/datasets/yeliudev/VideoMind-Dataset/tree/main/qvhighlights)。如在两个环境间共享验证标注，确保文件内容和视频 ID 一致。

```text
VideoMind/
├── model_zoo/
│   ├── Qwen2-VL-2B-Instruct/
│   └── VideoMind-2B-FT-QVHighlights/
└── data/qvhighlights/
    ├── highlight_val_release.jsonl
    ├── highlight_test_release.jsonl
    └── videos_3fps_480_noaudio/    # <vid>.mp4
```

只跑验证时，无需下载测试视频和测试标注。可选的本地抽帧脚本还需 Matplotlib、Pillow、FFmpeg 和 ffprobe。

[下一步，训练与评测](reproduction.md)
