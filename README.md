# grok-image-studio

Generate images from the command line with the **xAI image API**. Turn a short idea into a detailed prompt with Grok, add a style preset, and save the results with a searchable prompt log.

## Features

- Text-to-image through `POST /v1/images/generations`
- `--enhance`: Grok rewrites a short idea into a vivid, specific prompt
- Style presets: `photo`, `cinematic`, `pixel`, `blueprint`, `poster`
- Batch generation (`-n 1..10`)
- Saves PNG/JPG files with timestamped, readable names
- `prompts.jsonl` log, so you always know which prompt made which image
- `--dry-run` to preview the final prompt without spending credits

## Quick start

```bash
git clone https://github.com/lowemalone141-afk/grok-image-studio
cd grok-image-studio
export XAI_API_KEY="your-key"
python -m image_studio "Starship lifting off at sunset" --style cinematic
python -m image_studio "a Cybertruck camping on Mars" --enhance -n 3 --out ./mars
python -m image_studio "Falcon Heavy side boosters landing" --style poster --dry-run
```

## Example

```text
$ python -m image_studio "Starship lifting off at sunset" --style cinematic
prompt: Starship lifting off at sunset. cinematic still, dramatic lighting, anamorphic, film grain
saved images/20261205-183012-starship-lifting-off-at-sunset-cinematic-1.png
```

## Configuration

| Variable | Default | Description |
|---|---|---|
| `XAI_API_KEY` | – | Your xAI API key from https://console.x.ai (required for Grok features) |
| `GROK_MODEL` | `grok-4` | Grok model to use |
| `XAI_BASE_URL` | `https://api.x.ai/v1` | API base URL |
| `GROK_IMAGE_MODEL` | `grok-2-image` | Image model name (check the xAI docs for the latest) |

## Tests

```bash
pip install -r requirements.txt
pytest
```

All network/API calls are mocked in the tests, so no API key is needed.

## Roadmap

- [ ] Simple local web gallery for `prompts.jsonl`
- [ ] Prompt variations (seed-like batches)
- [ ] Upscaling with a local model

## License

MIT © 2026 Lowe Malone
