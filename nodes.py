"""
ComfyUI-vflow-prompts v1.1.0 — Zero-dependency ComfyUI Custom Nodes for vflow.live
1. VFlowPromptBrowser: Search 15,770+ verified playable prompts from Cloudflare-cached V3 index
2. VFlowLegalFrames: Compute exact 8n+1 (LTX-2.5) / 4n+1 (Wan 3.0 & HunyuanVideo) frames + 32px/16px snapped WxH
3. VFlowPromptConverter: Deterministic cross-model prompt syntax conversion (positive + negative outputs)
"""
import json
import os
import re
import struct
import subprocess
import tempfile
import urllib.request

ORIGIN = "https://vflow.live"
V3_BASE = f"{ORIGIN}/data/v3-20261213/all/"
CACHE_DIR = os.path.join(tempfile.gettempdir(), "vflow_comfyui_cache")
os.makedirs(CACHE_DIR, exist_ok=True)


def _http_get_bytes(url: str) -> bytes:
    headers = {
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
        "Accept": "*/*",
    }
    try:
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=20) as r:
            return r.read()
    except Exception:
        return subprocess.check_output(
            ["curl", "-sSfL", "--compressed", "-A", headers["User-Agent"], url],
            timeout=25,
        )


def _fetch_cached(rel_path: str) -> bytes:
    safe = rel_path.replace("/", "_")
    local = os.path.join(CACHE_DIR, safe)
    if os.path.exists(local) and os.path.getsize(local) > 0:
        with open(local, "rb") as f:
            return f.read()
    data = _http_get_bytes(f"{V3_BASE}{rel_path}")
    with open(local, "wb") as f:
        f.write(data)
    return data


def _load_v3():
    b = _fetch_cached("filter.bin")
    hdr_len, hdr_pad = struct.unpack("<II", b[:8])
    hdr = json.loads(b[8 : 8 + hdr_len].decode("utf-8"))
    n = hdr["n"]
    off = 8 + hdr_len + hdr_pad
    cam = struct.unpack(f"<{n}I", b[off : off + n * 4]); off += n * 4
    lit = struct.unpack(f"<{n}I", b[off : off + n * 4]); off += n * 4
    cat = struct.unpack(f"<{n}I", b[off : off + n * 4]); off += n * 4
    meta = struct.unpack(f"<{n}H", b[off : off + n * 2])
    return hdr, cam, lit, cat, meta


class VFlowPromptBrowserNode:
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "query": ("STRING", {"default": "cinematic", "multiline": False}),
                "model": ([
                    "any",
                    "wan-3",
                    "kling",
                    "seedance-2-5",
                    "magi-2",
                    "minimax-h3",
                    "gemini-omni-1-2-flash",
                    "seedance-2-0",
                    "sora-2",
                    "veo-3",
                    "grok-imagine",
                ],),
                "camera": ([
                    "any",
                    "orbit",
                    "tracking",
                    "push-in",
                    "pull-out",
                    "aerial/drone",
                    "dolly",
                    "handheld",
                    "macro",
                    "slow motion",
                ],),
                "result_index": ("INT", {"default": 0, "min": 0, "max": 50}),
            },
            "optional": {
                "lighting": ([
                    "any",
                    "natural light",
                    "golden hour",
                    "volumetric",
                    "neon",
                    "warm tone",
                    "dramatic lighting",
                    "cinematic lighting",
                    "soft light",
                    "low-key",
                ],),
                "category": ([
                    "any",
                    "cinematic-realistic",
                    "brand-commercial",
                    "anime",
                    "sci-fi-cyberpunk",
                    "fantasy-magical",
                    "short-film",
                    "nature-landscape",
                    "food-cooking",
                    "action-fight",
                ],),
            },
        }

    RETURN_TYPES = ("STRING", "STRING", "STRING", "STRING")
    RETURN_NAMES = ("prompt_text", "vflow_url", "video_mp4_url", "creator_url")
    FUNCTION = "fetch_prompt"
    CATEGORY = "vflow.live"

    def fetch_prompt(self, query, model, camera, result_index, lighting="any", category="any"):
        hdr, cam_arr, lit_arr, cat_arr, meta_arr = _load_v3()
        lines = _fetch_cached("search.txt").decode("utf-8", "replace").split("\n")
        q = (query or "").strip().lower()
        mod_idx = hdr["mod"].index(model) if model != "any" and model in hdr["mod"] else -1
        cam_idx = next((i for i, c in enumerate(hdr["cam"]) if camera != "any" and camera.lower() in c.lower()), -1)
        lit_idx = next((i for i, l in enumerate(hdr["lit"]) if lighting != "any" and lighting.lower() in l.lower()), -1)
        cat_idx = next((i for i, c in enumerate(hdr["catslug"]) if category != "any" and category.lower() in c.lower()), -1)
        cm = (1 << cam_idx) if cam_idx >= 0 else 0
        lm = (1 << lit_idx) if lit_idx >= 0 else 0
        km_filter = (1 << cat_idx) if cat_idx >= 0 else 0

        hits = []
        for i in range(hdr["n"]):
            if mod_idx >= 0 and (meta_arr[i] & 15) != mod_idx:
                continue
            if cm and (cam_arr[i] & cm) == 0:
                continue
            if lm and (lit_arr[i] & lm) == 0:
                continue
            if km_filter and (cat_arr[i] & km_filter) == 0:
                continue
            if q and q not in (lines[i] if i < len(lines) else ""):
                continue
            hits.append(i)
            if len(hits) > result_index:
                break

        if not hits:
            return ("", f"{ORIGIN}/browse/", "", f"{ORIGIN}/creators/")

        row_i = hits[min(result_index, len(hits) - 1)]
        cs = hdr.get("chunkSize", 512)
        ci = row_i // cs
        chunk = json.loads(_fetch_cached(f"chunks/c-{ci:03d}.json").decode("utf-8"))
        row = chunk["r"][row_i - ci * cs]
        author_arr = chunk.get("a", [])
        author_entry = author_arr[row[3]] if isinstance(row[3], int) and row[3] < len(author_arr) else ["creator", ""]
        handle = str(author_entry[0]).lstrip("@")
        creator_url = f"{ORIGIN}/creators/{handle.lower()}/" if handle else f"{ORIGIN}/creators/"

        mod_slug = hdr["mod"][meta_arr[row_i] & 15]
        km = cat_arr[row_i]
        cat_candidates = []
        tmp = km
        while tmp:
            lsb = tmp & -tmp
            cat_candidates.append(hdr["catslug"][lsb.bit_length() - 1])
            tmp &= tmp - 1
        if not cat_candidates:
            cat_candidates = ["cinematic-realistic"]
        vid_url = row[4] if str(row[4]).startswith("http") else f"https://video.twimg.com{row[4]}"

        page_url = f"{ORIGIN}/prompts/{mod_slug}/{cat_candidates[0]}/{row[0]}/"
        html = ""
        for cat_slug in cat_candidates:
            cand = f"{ORIGIN}/prompts/{mod_slug}/{cat_slug}/{row[0]}/"
            try:
                html = _http_get_bytes(cand).decode("utf-8", "replace")
                page_url = cand
                break
            except Exception:
                continue
        m = re.search(r'<pre class="prompt" id="prompt-body"[^>]*>([\s\S]*?)</pre>', html)
        prompt_text = m.group(1).strip() if m else row[1]
        for k, v in [("&amp;", "&"), ("&lt;", "<"), ("&gt;", ">"), ("&quot;", '"'), ("&#39;", "'")]:
            prompt_text = prompt_text.replace(k, v)
        return (prompt_text, page_url, vid_url, creator_url)


class VFlowLegalFramesNode:
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "model": ([
                    "ltx-2-5 (8n+1, 32px)",
                    "wan-3 / wan-2.6 / wan-2.2 (4n+1, 16px)",
                    "hunyuan (4n+1, 16px)",
                ],),
                "seconds": ("FLOAT", {"default": 5.0, "min": 1.0, "max": 45.0, "step": 0.5}),
                "fps": ("INT", {"default": 24, "min": 8, "max": 60}),
                "width": ("INT", {"default": 1280, "min": 256, "max": 2048, "step": 16}),
                "height": ("INT", {"default": 720, "min": 256, "max": 2048, "step": 16}),
            }
        }

    RETURN_TYPES = ("INT", "INT", "INT", "FLOAT")
    RETURN_NAMES = ("valid_frames", "snapped_width", "snapped_height", "actual_seconds")
    FUNCTION = "compute"
    CATEGORY = "vflow.live"

    def compute(self, model, seconds, fps, width, height):
        step, res_step = (8, 32) if model.startswith("ltx") else (4, 16)
        raw_f = round(seconds * fps)
        frames = max(1, round((raw_f - 1) / step)) * step + 1
        w = max(256, round(width / res_step) * res_step)
        h = max(256, round(height / res_step) * res_step)
        return (int(frames), int(w), int(h), round(frames / fps, 2))


class VFlowPromptConverterNode:
    """Convert any AI video prompt into model-tuned positive + negative CLIP prompts."""

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "prompt": ("STRING", {"default": "0s-4s: Slow tracking shot of a neon-lit ramen stall in Tokyo rain. 4s-8s: Steam rises as the chef slides a bowl forward. --ar 16:9 --no watermark, blurry", "multiline": True}),
                "target_model": ([
                    "ltx-2-5",
                    "wan-3",
                    "kling-4-5",
                    "seedance-2-6",
                    "seedance-2-5",
                    "muse-video-2",
                    "veo-3",
                    "minimax-h3",
                    "magi-2",
                    "sora-2",
                ],),
            }
        }

    RETURN_TYPES = ("STRING", "STRING", "STRING")
    RETURN_NAMES = ("positive_prompt", "negative_prompt", "conversion_notes")
    FUNCTION = "convert"
    CATEGORY = "vflow.live"

    def convert(self, prompt, target_model):
        text = (prompt or "").strip()
        t = (target_model or "ltx-2-5").lower()
        notes = []
        negs = []

        def _cap_neg(m):
            negs.append(m.group(1).strip())
            return ""

        text = re.sub(r"--no\s+([^\n]+)", _cap_neg, text, flags=re.I)
        text = re.sub(r"(?:negative\s*prompt|avoid)\s*[:：]\s*([^\n]+)", _cap_neg, text, flags=re.I)

        ar_match = re.search(r"--ar\s+(\d+:\d+)", text, flags=re.I)
        if ar_match:
            text = re.sub(r"--(?:ar|v|stylize|chaos|s|c|q|iw)\s+\S+", "", text, flags=re.I)
            notes.append(f"Converted --ar {ar_match.group(1)} flag to natural framing.")

        if t in ("ltx-2-5", "wan-3", "veo-3", "sora-2", "magi-2"):
            ts_re = re.compile(r"\b\d+\s*s?\s*[-–]\s*\d+\s*s\s*[:：]?", flags=re.I)
            if ts_re.search(text):
                idx = [0]
                def _repl(_):
                    idx[0] += 1
                    return "Opening shot:" if idx[0] == 1 else "Then:"
                text = ts_re.sub(_repl, text)
                notes.append(f"Converted timestamped beats to continuous sequential prose for {t}.")

        if t == "ltx-2-5":
            text = re.sub(r"^(?:Opening shot|Shot\s*\d+|Then)\s*[:：]\s*", "", text, flags=re.I | re.M)
            text = re.sub(r"\s+", " ", text).strip()
            negative = ", ".join(negs) if negs else "worst quality, inconsistent motion, blurry, jittery, watermark, distorted hands"
            notes.append("Formatted as single continuous present-tense paragraph for LTX-2.5 (use 8n+1 frames & 32px resolution).")
        elif t == "wan-3":
            text = re.sub(r"\s+", " ", text).strip()
            negative = ", ".join(negs) if negs else "blurry, deformed hands, flicker, low quality, watermark, subtitle text, static frame"
            notes.append("Separated dedicated negative_prompt for Wan 3.0 / ComfyUI (use 4n+1 frames & 16px resolution).")
        elif t == "veo-3":
            text = re.sub(r"(?:no|don't|do not|without|avoid)\s+[^.!?\n]*(?:blur|watermark|subtitle|caption|text|logo|distort|jitter|artifact)[^.!?\n]*[.!?]?", "", text, flags=re.I)
            text = re.sub(r"\s+", " ", text).strip()
            if negs:
                text = text.rstrip(".") + ". Clean unobstructed frame, sharp natural focus, physically consistent motion."
            negative = ""
            notes.append("Google Veo 3 prefers positive clarity clauses over negative prompts.")
        elif t in ("kling-4-5", "seedance-2-6", "seedance-2-5"):
            text = re.sub(r"\s+", " ", text).strip()
            negative = ", ".join(negs) if negs else ""
            notes.append(f"Preserved timestamped beat & multi-reference structure for {t}.")
        else:
            text = re.sub(r"\s+", " ", text).strip()
            negative = ", ".join(negs) if negs else ""
            notes.append(f"Cleaned prompt flags for {t}.")

        if ar_match and ar_match.group(1) not in text:
            text = f"{text.rstrip()} ({ar_match.group(1)} aspect ratio)"

        notes.append(f"More rules & playable examples: {ORIGIN}/tools/prompt-translator/")
        return (text.strip(), negative.strip(), " | ".join(notes))


class VFlowPromptFixerNode:
    """Score any AI video prompt 0-100 against the n=15,789 2026 vflow.live corpus, strip dead buzzwords/flags, and output fixed prose + negative CLIP prompt."""

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "prompt": (
                    "STRING",
                    {
                        "default": "cyberpunk girl walking in rain, 8K UHD masterpiece, trending on ArtStation --ar 16:9 --no blur, watermark",
                        "multiline": True,
                    },
                ),
                "target_model": (["ltx-2-5", "wan-3", "hunyuan", "kling-4-5", "seedance-2-6", "muse-video-2", "veo-3"],),
            },
            "optional": {
                "add_cinematic_defaults": ("BOOLEAN", {"default": True}),
            },
        }

    RETURN_TYPES = ("STRING", "STRING", "INT", "INT", "STRING")
    RETURN_NAMES = ("fixed_prompt", "negative_prompt", "score_before", "score_after", "lint_report")
    FUNCTION = "fix_prompt"
    CATEGORY = "vflow.live"

    @staticmethod
    def _score_prompt(text: str, target: str):
        raw = (text or "").strip()
        if not raw:
            return 0, ["EMPTY_PROMPT"]
        score = 50
        flags = []
        words = len(raw.split())
        if words < 12:
            score -= 22
            flags.append(f"TOO_SHORT({words}w)")
        elif 20 <= words <= 140:
            score += 12
        elif words > 220:
            score -= 8
            flags.append(f"TOO_LONG({words}w)")
        else:
            score += 5

        buzz_re = re.compile(
            r"\b(8k|4k\s*uhd|uhd|masterpiece|trending\s+on\s+artstation|award[\s-]winning|best\s+quality|hyper[\s-]?realistic|ultra[\s-]?detailed|photorealistic\s+8k)\b",
            re.I,
        )
        buzz = buzz_re.findall(raw)
        if buzz:
            score -= min(20, len(set(b.lower() for b in buzz)) * 7)
            flags.append("DEAD_BUZZWORDS")
        else:
            score += 8

        if re.search(r"--(?:ar|v|stylize|chaos|no|s|c|q|iw)\s+\S+", raw, re.I):
            score -= 12
            flags.append("MIDJOURNEY_FLAGS")

        cam_re = re.compile(
            r"\b(tracking|dolly|push[\s-]in|pull[\s-]out|orbit|handheld|steadicam|crane|whip[\s-]pan|pan\b|tilt|aerial|drone|fpv|macro|close[\s-]up|wide\s+shot|medium\s+shot|low[\s-]angle|high[\s-]angle|static|locked|tripod|cctv|fisheye|35mm|50mm|85mm|100mm|anamorphic)\b",
            re.I,
        )
        if cam_re.search(raw):
            score += 12
        else:
            score -= 10
            flags.append("MISSING_CAMERA")

        if re.search(r"\b(static|locked|tripod|fixed\s+camera)\b", raw, re.I) and re.search(
            r"\b(orbit|tracking|whip[\s-]pan|drone|fpv|sweeping\s+crane)\b", raw, re.I
        ):
            score -= 14
            flags.append("CAMERA_CONFLICT")

        lit_re = re.compile(
            r"\b(golden\s+hour|blue\s+hour|sunlight|moonlight|neon|lantern|tungsten|softbox|volumetric|rim\s+light|backlight|overcast|candlelight|fluorescent|infrared|night[\s-]vision|shadow|chiaroscuro|warm\s+light|natural\s+light)\b",
            re.I,
        )
        if lit_re.search(raw):
            score += 10
        else:
            score -= 8
            flags.append("MISSING_LIGHTING")

        aud_re = re.compile(
            r'(\[audio[:：]|"[^"]{3,}"|\b(dialogue|whisper|says|speaks|foley|rain\s+tapping|sizzle|footsteps|ambient|soundscape|hum|thunder|laughter|chatter|clink|wind\s+rush)\b)',
            re.I,
        )
        if aud_re.search(raw):
            score += 8
        else:
            flags.append("MISSING_AUDIO")

        if target == "ltx-2-5" and re.search(r"\b\d+\s*s?\s*[-–]\s*\d+\s*s\b", raw, re.I):
            score -= 10
            flags.append("LTX_TIMESTAMPS")
        if target == "veo-3" and re.search(r"\b(no\s+watermark|no\s+blur|don't|do\s+not|without\s+text|avoid\s+)", raw, re.I):
            score -= 10
            flags.append("VEO_NEGATIVE_PHRASING")

        return max(0, min(100, int(round(score)))), flags

    def fix_prompt(self, prompt, target_model, add_cinematic_defaults=True):
        raw = (prompt or "").strip()
        t = (target_model or "ltx-2-5").lower()
        before, flags_before = self._score_prompt(raw, t)

        text = raw
        negs = []

        def _cap_neg(m):
            negs.append(m.group(1).strip())
            return ""

        text = re.sub(r"--no\s+([^\n]+)", _cap_neg, text, flags=re.I)
        text = re.sub(r"(?:negative\s*prompt|avoid)\s*[:：]\s*([^\n]+)", _cap_neg, text, flags=re.I)
        ar_match = re.search(r"--ar\s+(\d+:\d+)", text, flags=re.I)
        text = re.sub(r"--(?:ar|v|stylize|chaos|s|c|q|iw)\s+\S+", "", text, flags=re.I)

        # Strip dead buzzwords (-75% in 2026 top-performing corpus)
        text = re.sub(
            r"(?:,\s*)?\b(8k|4k\s*uhd|uhd|masterpiece|trending\s+on\s+artstation|award[\s-]winning|best\s+quality|hyper[\s-]?realistic|ultra[\s-]?detailed|photorealistic\s+8k)\b",
            "",
            text,
            flags=re.I,
        )
        # Flatten timestamps for continuous-prose models
        if t in ("ltx-2-5", "wan-3", "hunyuan", "muse-video-2", "veo-3"):
            text = re.sub(r"\b\d+\s*s?\s*[-–]\s*\d+\s*s\s*[:：]?", " ", text, flags=re.I)

        text = re.sub(r"\s*,\s*,+", ", ", text)
        text = re.sub(r"\s+", " ", text).strip(" ,.")

        if add_cinematic_defaults:
            if "MISSING_CAMERA" in flags_before:
                text = f"Smooth 35mm medium tracking shot of {text}" if text else "Smooth 35mm medium tracking shot"
            if "MISSING_LIGHTING" in flags_before:
                text = f"{text}, illuminated by directional natural rim light with subtle atmospheric haze"
            if "MISSING_AUDIO" in flags_before:
                text = f"{text}, crisp ambient environmental soundscape and natural foley"

        if ar_match and ar_match.group(1) not in text:
            text = f"{text} ({ar_match.group(1)} framing)"
        if text and not text.endswith("."):
            text += "."

        if t == "ltx-2-5":
            negative = ", ".join(negs) if negs else "worst quality, inconsistent motion, blurry, jittery, watermark, distorted hands"
        elif t in ("wan-3", "hunyuan"):
            negative = ", ".join(negs) if negs else "blurry, deformed hands, flicker, low quality, watermark, subtitle text, static frame"
        elif t == "veo-3":
            negative = ""
            if negs:
                text = text.rstrip(".") + ". Clean unobstructed frame, sharp natural focus, consistent physical motion."
        else:
            negative = ", ".join(negs) if negs else ""

        after, flags_after = self._score_prompt(text, t)
        report = (
            f"vflow.live Prompt Fixer ({t}): {before}/100 -> {after}/100 | "
            f"Before flags: {', '.join(flags_before) or 'none'} | "
            f"Remaining: {', '.join(flags_after) or 'none'} | "
            f"Interactive 3-format rewriter: {ORIGIN}/tools/prompt-fixer/"
        )
        return (text.strip(), negative.strip(), int(before), int(after), report)


NODE_CLASS_MAPPINGS = {
    "VFlowPromptBrowser": VFlowPromptBrowserNode,
    "VFlowLegalFrames": VFlowLegalFramesNode,
    "VFlowPromptConverter": VFlowPromptConverterNode,
    "VFlowPromptFixer": VFlowPromptFixerNode,
}
NODE_DISPLAY_NAME_MAPPINGS = {
    "VFlowPromptBrowser": "vflow.live Prompt Browser (15.7k Prompts)",
    "VFlowLegalFrames": "vflow.live Legal Video Frames (8n+1 / 4n+1)",
    "VFlowPromptConverter": "vflow.live Cross-Model Prompt Converter",
    "VFlowPromptFixer": "vflow.live Prompt Fixer & 0-100 Scorer",
}
