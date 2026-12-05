"""Generate images with the xAI image API, with optional Grok prompt enhancement and style presets."""
from __future__ import annotations

import base64
import datetime as dt
import json
import os
import re
import urllib.request
from pathlib import Path

from .grok import GrokClient

STYLES = {
    "none": "",
    "photo": "photorealistic, natural lighting, 35mm lens, high detail",
    "cinematic": "cinematic still, dramatic lighting, anamorphic, film grain",
    "pixel": "pixel art, 16-bit, crisp pixels, limited palette",
    "blueprint": "technical blueprint drawing, white lines on blue paper, annotations",
    "poster": "retro space-age travel poster, bold shapes, vintage print texture",
}

ENHANCE_SYSTEM = ("You rewrite short image ideas into one vivid, specific image prompt (max 80 words): "
                  "subject, setting, composition, lighting, mood. Return only the prompt.")


def build_prompt(idea: str, style: str = "none") -> str:
    if style not in STYLES:
        raise ValueError(f"unknown style {style!r}; choose from {', '.join(STYLES)}")
    idea = idea.strip().rstrip(".")
    return f"{idea}. {STYLES[style]}" if STYLES[style] else idea


def enhance(client: GrokClient, idea: str) -> str:
    return client.ask(idea, system=ENHANCE_SYSTEM, temperature=0.8).strip().strip('"')


def generate(client: GrokClient, prompt: str, n: int = 1, model: str | None = None) -> list[bytes]:
    """Return raw image bytes for n images."""
    if not 1 <= n <= 10:
        raise ValueError("n must be between 1 and 10")
    data = client._post("/images/generations", {
        "model": model or os.environ.get("GROK_IMAGE_MODEL", "grok-2-image"),
        "prompt": prompt, "n": n, "response_format": "b64_json"})
    images = []
    for item in data.get("data", []):
        if item.get("b64_json"):
            images.append(base64.b64decode(item["b64_json"]))
        elif item.get("url"):
            with urllib.request.urlopen(item["url"], timeout=60) as r:
                images.append(r.read())
    return images


def slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:40] or "image"


def save_images(images: list[bytes], prompt: str, out_dir: str | Path, now: dt.datetime | None = None) -> list[Path]:
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    stamp = (now or dt.datetime.now()).strftime("%Y%m%d-%H%M%S")
    paths = []
    for i, img in enumerate(images, 1):
        ext = "png" if img[:4] == b"\x89PNG" else "jpg"
        p = out / f"{stamp}-{slug(prompt)}-{i}.{ext}"
        p.write_bytes(img)
        paths.append(p)
    log = out / "prompts.jsonl"
    with log.open("a", encoding="utf-8") as f:
        f.write(json.dumps({"time": stamp, "prompt": prompt, "files": [p.name for p in paths]}) + "\n")
    return paths
