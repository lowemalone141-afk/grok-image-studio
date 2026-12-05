"""CLI: python -m image_studio "a Cybertruck on Mars" --style cinematic --enhance -n 2"""
from __future__ import annotations

import argparse
import sys

from .grok import GrokClient, GrokError
from .studio import STYLES, build_prompt, enhance, generate, save_images


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="grok-image-studio")
    p.add_argument("idea", nargs="+")
    p.add_argument("--style", default="none", choices=list(STYLES))
    p.add_argument("--enhance", action="store_true", help="let Grok expand the idea first")
    p.add_argument("-n", type=int, default=1)
    p.add_argument("--out", default="images")
    p.add_argument("--dry-run", action="store_true", help="print the final prompt only")
    a = p.parse_args(argv)
    client = GrokClient()
    idea = " ".join(a.idea)
    try:
        if a.enhance:
            idea = enhance(client, idea)
        prompt = build_prompt(idea, a.style)
        print(f"prompt: {prompt}")
        if a.dry_run:
            return 0
        for path in save_images(generate(client, prompt, a.n), prompt, a.out):
            print(f"saved {path}")
    except (GrokError, ValueError) as e:
        print(f"error: {e}", file=sys.stderr); return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
