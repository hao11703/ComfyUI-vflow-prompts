# ComfyUI-vflow-prompts

[![ComfyUI Registry](https://img.shields.io/badge/ComfyUI%20Registry-comfyui--vflow--prompts-10b981?style=flat-square)](https://registry.comfy.org/publishers/vflowlive/nodes/comfyui-vflow-prompts)
[![vflow.live](https://img.shields.io/badge/vflow.live-15%2C789%20Playable%20Prompts-0ea5e9?style=flat-square)](https://vflow.live/)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg?style=flat-square)](LICENSE)

Zero-dependency ComfyUI custom nodes + **6 drag-and-drop video workflow JSONs** for **[vflow.live](https://vflow.live/)**:

1. **`VFlowPromptBrowser`** — Search **15,789 verified playable AI video prompts** across Wan 3.0, Kling 4.5, Seedance 2.5/2.6, MAGI-2, MiniMax H3, Gemini Omni 1.2 Flash, Sora 2, and Veo 3 straight into `CLIP Text Encode` using vflow.live's Cloudflare-cached `~80 KB` V3 columnar index.
2. **`VFlowLegalFrames`** — Automatically snap duration, FPS, width, and height to exact temporal strides (**`8n+1` & `32px`** for **LTX-2.5**, **`4n+1` & `16px`** for **Wan 3.0 / Wan 2.6 / Wan 2.2 / HunyuanVideo**) to prevent latent shape crashes.
3. **`VFlowPromptConverter`** — Deterministically translate any prompt into model-tuned **`positive_prompt`** and **`negative_prompt`** outputs for LTX-2.5, Wan 3.0, Veo 3, Kling 4.5, Seedance 2.6, Muse Video 2, MAGI-2, and MiniMax H3.
4. **`VFlowPromptFixer`** *(New in v1.2.0)* — Score any raw/vague prompt **`0–100`** against our `n=15,789` 2026 corpus benchmarks, strip dead buzzwords (`8K UHD, masterpiece, trending on ArtStation`) and Midjourney flags, add missing camera/lighting/audio mechanics, and output clean single-take prose + separate `negative_prompt` straight into `CLIPTextEncode`! Pairs with the interactive web tool at [vflow.live/tools/prompt-fixer/](https://vflow.live/tools/prompt-fixer/).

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

## 6 Ready-to-Import ComfyUI Video Workflows (`workflows/`)

Drag and drop any `.json` file below directly onto your ComfyUI canvas (each includes an embedded setup `Note` with exact frame/VRAM rules):

| Workflow JSON | Target Model | Legal Frame / Grid Rule | What It Does | Direct Download |
|---|---|---|---|---|
| **LTX-2.5 Legal-Frame T2V** | LTX-2.5 | `8n+1` · `32px` | Searches live `vflow.live` prompts → converts to continuous LTX-2.5 prose → snaps legal `121` frames (`5s @ 24fps`) & `1280×704` → feeds `EmptyLTXVLatentVideo` | [Download JSON](workflows/01-ltx-2-5-legal-frames-t2v-vflow.json) |
| **Wan 3.0 Continuous Long-Take T2V** | Wan 3.0 / 2.2 | `4n+1` · `16px` | Pulls Wan 3.0 prompts from `vflow.live` → splits clean `positive` & `negative` CLIP inputs → snaps `81`/`121` legal frames (`4n+1`) for `EmptyHunyuanLatentVideo` | [Download JSON](workflows/02-wan-3-0-long-take-t2v-vflow.json) |
| **Wan 3.0 I2V First-to-Last Frame** | Wan 3.0 I2V | `4n+1` · `16px` | Loads start/reference image → snaps matching `4n+1` frames & `16px` dimensions → wires live converted `vflow.live` motion prompt | [Download JSON](workflows/03-wan-3-0-i2v-first-last-frame-vflow.json) |
| **LTX-2.5 Low-VRAM (8GB–12GB GPU)** | LTX-2.5 FP8/GGUF | `8n+1` · `32px` (`768×512`, `97f`) | Pre-configured safe `97`-frame (`8×12+1`) & `768×512` resolution with VAE tiling notes calibrated via [vflow.live ComfyUI Calculator](https://vflow.live/tools/comfyui-video-calculator/) | [Download JSON](workflows/04-ltx-2-5-low-vram-12gb-gguf-vflow.json) |
| **Multi-Model Prompt Remix Studio** | Kling 4.5 / Seedance 2.6 / MAGI-2 → LTX-2.5 & Wan 3.0 | `8n+1` & `4n+1` | Pulls top-rated Kling / Seedance / MAGI-2 prompts from `vflow.live` and outputs side-by-side LTX-2.5 + Wan 3.0 converted prompts + legal frame dimensions | [Download JSON](workflows/05-multi-model-prompt-remix-studio-vflow.json) |
| **Prompt Fixer & Scorer Cleaner** *(New)* | LTX-2.5 & Wan 3.0 | `8n+1` · `32px` | Fixes vague/buzzword-heavy prompts inside ComfyUI (`0–100` score jump) → outputs clean positive + negative CLIP encodings + legal `121` frames | [Download JSON](workflows/06-prompt-fixer-ltx-wan-cleaner-vflow.json) |

See [workflows/README.md](workflows/README.md) for model checkpoint notes and VRAM recommendations.

---

## Companion Free Tools & Playable Hubs (vflow.live)

- **AI Video Prompt Fixer & 0–100 Scorer**: https://vflow.live/tools/prompt-fixer/
- **Prompt Card PNG Studio (Ray.so for AI Video Prompts)**: https://vflow.live/tools/prompt-card/
- **Zero-Extension Browser Prompt Copilot (Bookmarklet + Userscript)**: https://vflow.live/tools/copilot/
- **8-Model Side-by-Side Showdown (`/vs/`)**: https://vflow.live/vs/
- **60 Free Downloadable 2026 Prompt Packs**: https://vflow.live/packs/
- **10-Round Blind Model Arena**: https://vflow.live/arena/
- **ComfyUI Frame & VRAM Calculator**: https://vflow.live/tools/comfyui-video-calculator/
- **Cross-Model Prompt Translator**: https://vflow.live/tools/prompt-translator/
- **MCP Server + JSON Schema + `lint` CLI + 4 Agent Skills**: https://github.com/hao11703/vflow-mcp
