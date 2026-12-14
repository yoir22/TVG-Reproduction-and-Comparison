# Sources and licenses

This independent reproduction collects two upstream projects. Copyright and licensing terms remain with their respective authors. No upstream endorsement is implied.

| Component | Upstream and attribution | Terms included here |
|---|---|---|
| Sim-DETR | [SooLab/Sim-DETR](https://github.com/SooLab/Sim-DETR/tree/1965e994bd4ef486c2a9b137ef4b0b57837330c3). The upstream license also credits Jie Lei for [Moment-DETR](https://github.com/jayleicn/moment_detr). Its README credits TR-DETR. | [Original MIT notices](Sim-DETR/LICENSE) |
| VideoMind | [yeliudev/VideoMind](https://github.com/yeliudev/VideoMind/tree/6721d2564eeb9ea8ab6c0ab8eaa39bd231ee8927), VideoMind Team and Ye Liu, 2025 | [BSD-3-Clause](VideoMind/LICENSE) |
| Attention, transformer and evaluation utilities | Source comments credit [DAB-DETR](https://github.com/IDEA-Research/DAB-DETR), [Conditional DETR](https://github.com/Atten4Vis/ConditionalDETR), [DETR](https://github.com/facebookresearch/detr), [MMAction2](https://github.com/open-mmlab/mmaction2) and [PyTorch](https://github.com/pytorch/pytorch) | [Apache-2.0](licenses/Apache-2.0.txt) and [PyTorch notices](licenses/PyTorch.txt), as applicable |
| VideoMind processing and evaluation | [Qwen vision utilities](https://github.com/QwenLM/Qwen2.5-VL) and [UniVTG](https://github.com/showlab/UniVTG) as credited in the corresponding files | [Apache-2.0](licenses/Apache-2.0.txt) and [UniVTG MIT](licenses/UniVTG.txt) |

The original file headers and citations are retained. See the [change summary](docs/reproduction.md) for packaging and reproduction changes. Upstream benchmark tables in the project subdirectories refer to the original authors' experiments. The validation results in the [main README](README.md) were recomputed from the two saved prediction files.

## Upstream illustrations and branding

The model descriptions link to the authors’ [Sim-DETR architecture diagram](https://github.com/SooLab/Sim-DETR/blob/1965e994bd4ef486c2a9b137ef4b0b57837330c3/assets/framework.png) and [VideoMind method diagram](https://github.com/yeliudev/VideoMind/blob/6721d2564eeb9ea8ab6c0ab8eaa39bd231ee8927/.github/method.png). The [VideoMind logo](https://github.com/yeliudev/VideoMind/blob/6721d2564eeb9ea8ab6c0ab8eaa39bd231ee8927/.github/logo.png) and [demo icons](https://github.com/yeliudev/VideoMind/tree/6721d2564eeb9ea8ab6c0ab8eaa39bd231ee8927/demo/assets) can be viewed at their original source. This edition uses text links and Gradio’s default chat appearance. The names identify the methods under study.

The [duration comparison](visualizations/quantitative/duration-map.png) was plotted for this reproduction from the two models’ validation metrics. The four-query timeline uses selected dataset annotations as described below.

## Data and example visualization

[QVHighlights](https://github.com/jayleicn/moment_detr) was introduced by Jie Lei, Tamara L. Berg and Mohit Bansal. The [annotation license](https://github.com/SooLab/Sim-DETR/blob/main/data/LICENSE) is [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). The [four-query timeline](visualizations/qualitative/windows.svg) selects and redraws four annotated time windows or groups of windows with model predictions and is distributed under the same license. Dataset files, source video footage, features and model weights are excluded. Obtain them under the terms of their original providers.

For academic use, please cite the upstream papers linked from [Sim-DETR](Sim-DETR/README.md), [VideoMind](VideoMind/README.md) and [QVHighlights](https://github.com/jayleicn/moment_detr).
