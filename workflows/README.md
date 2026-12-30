# ComfyUI Video Workflows (vflow.live)

5 drag-and-drop ComfyUI workflows pre-wired with **`ComfyUI-vflow-prompts` v1.1.0** (`VFlowPromptBrowser`, `VFlowPromptConverter`, `VFlowLegalFrames`) and embedded setup notes linking to the free [vflow.live ComfyUI Video Calculator](https://vflow.live/tools/comfyui-video-calculator/).

## Quick Setup

```bash
comfy node install comfyui-vflow-prompts
```

Then drag any `.json` file directly into ComfyUI:

| # | File | Model & Stride | Best For |
|---|---|---|---|
| 1 | [`01-ltx-2-5-legal-frames-t2v-vflow.json`](01-ltx-2-5-legal-frames-t2v-vflow.json) | **LTX-2.5** (`8n+1`, `32px`) | Standard 16GB–24GB Text-to-Video (`121` frames = `5.04s @ 24fps`, `1280×704`) |
| 2 | [`02-wan-3-0-long-take-t2v-vflow.json`](02-wan-3-0-long-take-t2v-vflow.json) | **Wan 3.0 / 2.2** (`4n+1`, `16px`) | Continuous Text-to-Video (`81`–`121` frames) with auto-separated negative CLIP prompt |
| 3 | [`03-wan-3-0-i2v-first-last-frame-vflow.json`](03-wan-3-0-i2v-first-last-frame-vflow.json) | **Wan 3.0 I2V** (`4n+1`, `16px`) | Image-to-Video product / character animation from a start keyframe |
| 4 | [`04-ltx-2-5-low-vram-12gb-gguf-vflow.json`](04-ltx-2-5-low-vram-12gb-gguf-vflow.json) | **LTX-2.5 FP8/GGUF** (`8n+1`, `32px`) | 8GB–12GB GPUs (`97` frames @ `768×512` + `VAEDecodeTiled`) |
| 5 | [`05-multi-model-prompt-remix-studio-vflow.json`](05-multi-model-prompt-remix-studio-vflow.json) | **Kling / Seedance / MAGI-2 → LTX-2.5 & Wan 3.0** | Zero-GPU prompt mining & dual-model syntax translation from `vflow.live` |
| 6 | [`06-prompt-fixer-ltx-wan-cleaner-vflow.json`](06-prompt-fixer-ltx-wan-cleaner-vflow.json) | **LTX-2.5 / Wan 3.0 (`VFlowPromptFixer`)** | Scores raw prompts `0–100`, strips dead buzzwords/flags, and outputs clean Positive + Negative CLIP inputs |

## Legal Frame & Resolution Reference

- **LTX-2.5**: `frames = 8n + 1` (`49, 73, 97, 121, 161, 241`), width & height divisible by `32` (`768×512`, `1280×736`). Guide: https://vflow.live/guides/ltx-2-5-prompts/
- **Wan 3.0 / Wan 2.2 / HunyuanVideo**: `frames = 4n + 1` (`49, 65, 81, 97, 121`), width & height divisible by `16` (`832×480`, `1280×720`). Prompts: https://vflow.live/prompts/wan-3/
- **Interactive GPU VRAM & Frame Calculator**: https://vflow.live/tools/comfyui-video-calculator/
- **Cross-Model Prompt Translator**: https://vflow.live/tools/prompt-translator/
