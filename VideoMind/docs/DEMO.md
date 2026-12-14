# Local Gradio Demo for VideoMind

## 🛠️ Environment Setup

Please refer to [EVAL.md](EVAL.md) for setting up the environment and preparing the checkpoints.

This independent demo links to the [original VideoMind project](https://github.com/yeliudev/VideoMind) and uses Gradio’s default chat appearance. The model and checkpoint requirements are unchanged.

Upload a video you have permission to use, or place optional [upstream example clips](https://huggingface.co/spaces/yeliudev/VideoMind-2B/tree/main/data) in `demo/examples/` before starting the app. The example gallery and Random button appear only when matching local clips are present.

## 🕹️ Launch Demo

Run the following command to launch Gradio demo locally.

```shell
# Set Python path
export PYTHONPATH="./:$PYTHONPATH"

# Launch demo
python demo/app.py
```

If success, the terminal would display `Running on local URL: http://0.0.0.0:7860`. You may then visit the link via your browser.
