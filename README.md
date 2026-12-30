# ComfyUI-vflow-prompts

[![ComfyUI Registry](https://img.shields.io/badge/ComfyUI%20Registry-comfyui--vflow--prompts-10b981?style=flat-square)](https://registry.comfy.org/publishers/vflowlive/nodes/comfyui-vflow-prompts)
[![vflow.live](https://img.shields.io/badge/vflow.live-15%2C770%2B%20Playable%20Prompts-0ea5e9?style=flat-square)](https://vflow.live/)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg?style=flat-square)](LICENSE)

Zero-dependency ComfyUI custom nodes + **5 drag-and-drop video workflow JSONs** for **[vflow.live](https://vflow.live/)**:

1. **`VFlowPromptBrowser`** — Search **15,770+ verified playable AI video prompts** across Wan 3.0, Kling 4.5, Seedance 2.5/2.6, MAGI-2, MiniMax H3, Gemini Omni 1.2 Flash, Sora 2, and Veo 3 straight into `CLIP Text Encode` using vflow.live's Cloudflare-cached `~80 KB` V3 columnar index. Supports keyword, model, camera movement, lighting, and category filters, and outputs `(prompt_text, vflow_url, video_mp4_url, creator_url)`.
2. **`VFlowLegalFrames`** — Automatically snap duration, FPS, width, and height to exact temporal strides (**`8n+1` & `32px`** for **LTX-2.5**, **`4n+1` & `16px`** for **Wan 3.0 / Wan 2.6 / Wan 2.2 / HunyuanVideo**) to prevent latent shape crashes and stretched audio/video timing.
3. **`VFlowPromptConverter`** *(New in v1.1.0)* — Deterministically translate any prompt (e.g., timestamped Kling 4.5 / Seedance 2.6 beats or `--ar`/`--no` flags) into model-tuned **`positive_prompt`** and **`negative_prompt`** outputs for LTX-2.5, Wan 3.0, Veo 3, Kling 4.5, Seedance 2.6, Muse Video 2, MAGI-2, and MiniMax H3.

---

## Install

### Option 1: ComfyUI Registry / ComfyUI-Manager (Recommended)
```bash
comfy node install comfyui-vflow-prompts
```
Official Registry page: https://registry.comfy.org/publishers/vflowlive/nodes/comfyui-vflow-prompts

### Option 2: Manual Git Clone
```bash
cd ComfyUI/custom_nodes
git clone https://github.com/hao11703/ComfyUI-vflow-prompts.git
```
Restart ComfyUI — **no `pip install` needed** (pure Python standard library, zero API keys, zero login).

---

## 5 Ready-to-Import ComfyUI Video Workflows (`workflows/`)

Drag and drop any `.json` file below directly onto your ComfyUI canvas (each includes an embedded setup `Note` with exact frame/VRAM rules):

| Workflow JSON | Target Model | Legal Frame / Grid Rule | What It Does | Direct Download |
|---|---|---|---|---|
| **LTX-2.5 Legal-Frame T2V** | LTX-2.5 | `8n+1` · `32px` | Searches live `vflow.live` prompts → converts to continuous LTX-2.5 prose → snaps legal `121` frames (`5s @ 24fps`) & `1280×704` → feeds `EmptyLTXVLatentVideo` | [Download JSON](workflows/01-ltx-2-5-legal-frames-t2v-vflow.json) |
| **Wan 3.0 Continuous Long-Take T2V** | Wan 3.0 / 2.2 | `4n+1` · `16px` | Pulls Wan 3.0 prompts from `vflow.live` → splits clean `positive` & `negative` CLIP inputs → snaps `81`/`121` legal frames (`4n+1`) for `EmptyHunyuanLatentVideo` | [Download JSON](workflows/02-wan-3-0-long-take-t2v-vflow.json) |
| **Wan 3.0 I2V First-to-Last Frame** | Wan 3.0 I2V | `4n+1` · `16px` | Loads start/reference image → snaps matching `4n+1` frames & `16px` dimensions → wires live converted `vflow.live` motion prompt | [Download JSON](workflows/03-wan-3-0-i2v-first-last-frame-vflow.json) |
| **LTX-2.5 Low-VRAM (8GB–12GB GPU)** | LTX-2.5 FP8/GGUF | `8n+1` · `32px` (`768×512`, `97f`) | Pre-configured safe `97`-frame (`8×12+1`) & `768×512` resolution with VAE tiling notes calibrated via [vflow.live ComfyUI Calculator](https://vflow.live/tools/comfyui-video-calculator/) | [Download JSON](workflows/04-ltx-2-5-low-vram-12gb-gguf-vflow.json) |
| **Multi-Model Prompt Remix Studio** | Kling 4.5 / Seedance 2.6 / MAGI-2 → LTX-2.5 & Wan 3.0 | `8n+1` & `4n+1` | Pulls top-rated Kling / Seedance / MAGI-2 prompts from `vflow.live` and outputs side-by-side LTX-2.5 + Wan 3.0 converted prompts + legal frame dimensions | [Download JSON](workflows/05-multi-model-prompt-remix-studio-vflow.json) |

See [workflows/README.md](workflows/README.md) for model checkpoint notes and VRAM recommendations.

---

## Companion Ecosystem & Free Tools (vflow.live)

- **ComfyUI Frame & VRAM Calculator**: https://vflow.live/tools/comfyui-video-calculator/
- **Cross-Model Prompt Translator**: https://vflow.live/tools/prompt-translator/
- **Interactive Visual Prompt Builder**: https://vflow.live/generator/
- **LTX-2.5 Prompting Guide**: https://vflow.live/guides/ltx-2-5-prompts/
- **Wan 3.0 Playable Prompt Library**: https://vflow.live/prompts/wan-3/
- **145 Open-Source AI Video Tools**: https://vflow.live/tools/
- **MCP Server + Coding-Agent Skill + Browser Copilot Userscript**: https://github.com/hao11703/vflow-mcp
