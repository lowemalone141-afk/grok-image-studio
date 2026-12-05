import base64
import datetime as dt
import json

import pytest

from image_studio.grok import GrokClient
from image_studio.studio import build_prompt, generate, save_images

PNG = b"\x89PNG\r\n\x1a\nfake"


def test_build_prompt_style():
    assert build_prompt("A rocket.", "pixel").startswith("A rocket. pixel art")
    assert build_prompt("A rocket", "none") == "A rocket"
    with pytest.raises(ValueError):
        build_prompt("x", "watercolor-ish")


def test_generate_decodes_b64(monkeypatch):
    c = GrokClient(api_key="k")
    seen = {}

    def fake_post(path, payload):
        seen.update(path=path, payload=payload)
        return {"data": [{"b64_json": base64.b64encode(PNG).decode()}] * payload["n"]}

    monkeypatch.setattr(c, "_post", fake_post)
    imgs = generate(c, "starship at sunset", n=2)
    assert imgs == [PNG, PNG]
    assert seen["path"] == "/images/generations" and seen["payload"]["n"] == 2


def test_generate_bad_n():
    with pytest.raises(ValueError):
        generate(GrokClient(api_key="k"), "x", n=0)


def test_save_images_and_log(tmp_path):
    paths = save_images([PNG, b"jpgdata"], "Starship at sunset!", tmp_path, dt.datetime(2026, 1, 2, 3, 4, 5))
    assert [p.name for p in paths] == ["20260102-030405-starship-at-sunset-1.png",
                                       "20260102-030405-starship-at-sunset-2.jpg"]
    entry = json.loads((tmp_path / "prompts.jsonl").read_text().strip())
    assert entry["prompt"] == "Starship at sunset!"
