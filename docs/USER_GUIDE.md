# User Guide

## What it does

1. Reads URL lists and groups them by keyword categories.
2. Scrapes page text (with disk cache to avoid repeat downloads).
3. Extracts **principles**, **policies**, **values**, and **goals** per page via an LLM.
4. Writes per-site and compiled aggregates for downstream writing.
5. Generates long-form essays per aggregate category.
6. Optionally generates images per essay (GPT Image model).
7. Synthesizes a full political platform JSON from extracted concepts.
8. Renders Markdown and static HTML for the platform.
9. Generates platform-themed images (GPT Image model).

## Local metadata organization

The standalone organizer takes an ordered UTF-8 JSON array. A record can supply `url`, `title`, `description`, and a `tags` array of strings. Missing fields contribute no text. The loader applies `MAX_LINKS` before the categorizer groups records, and the output preserves the records within each bucket. See the [offline fixture](TESTING.md#offline-manuscript-fixture) for a local demonstration without external services.

## Full workflow prerequisites

- Python 3.12+, `uv`, OpenAI API key with billing appropriate for chat + image usage
- `bestofnow_urls.json` and `bestofnow_tags.json` in the repo root (see `src/utils/config.validate_files()` when you add validation to your entry path)

## Install and run

```bash
uv venv && source .venv/bin/activate
uv sync --all-extras
# or: uv pip install -r requirements.txt
cp .env.example .env
# set OPENAI_API_KEY

uv run python -m src.main
```

## Environment

| Variable | Notes |
|----------|------|
| `OPENAI_API_KEY` | Used by provider-backed stages |
| `TIMEOUT` | Scraping timeout (seconds); not the name `REQUEST_TIMEOUT` in `.env` |
| `MAX_LINKS` | Default 40. A nonpositive value keeps all loaded rows |
| `GPT_MODEL` | Chat completions for extraction, platform, essays, essay-image prompts (default `gpt-5.6-sol`) |
| `IMAGE_MODEL` | Platform images (`generate_images.py`; default `gpt-image-2.6-sunburst`) |
| `ESSAY_IMAGE_MODEL` | Essay images (`generate_essay_images.py`; default `gpt-image-2.6-sunburst`) |
| `LINKS_LOGS_DIR` | Optional override for the log output directory (default `logs/`) |
| `LOG_LEVEL` | e.g. `DEBUG` for verbose logs |

## Outputs (under `output/`)

| Path | Description |
|------|-------------|
| `extracted_concepts.json` | Per-site extractions |
| `extracted_concepts_text.txt` | Human-readable mirror |
| `site_specific/` | Per URL / category JSON |
| `compiled/` | Aggregated JSON + summaries |
| `essays/` | `*_essay.md` |
| `essay_images/` | PNGs + `generation_summary.json` |
| `political_platform.json` | Platform sections + executive summary |
| `political_platform.md` / `.html` | Rendered platform |
| `platform_images/` | Platform image set |

Logs: `logs/` and stage-specific files referenced in `get_logger(...)`.

## CLI shortcuts

```bash
uv run python -m src.main --skip-scrape          # reuse cached/scraped data
uv run python -m src.main --skip-images        # skip platform images (stage 9)
uv run python -m src.main --skip-essay-images  # skip stage 6
uv run python -m src.main --only-extract       # only stage 3
```

Passing more than one `--only-*` flag runs every requested stage in pipeline order (for example, `--only-extract --only-analyze` runs extract and then analyze).

## Troubleshooting

- **Missing input files**: ensure `bestofnow_urls.json` / `bestofnow_tags.json` paths match `src/utils/config.py`.
- **429 / billing errors**: reduce `MAX_LINKS`, skip essay or image stages, or check OpenAI quota.
- **Stale scrape**: delete `cached_data/` for that host or use `--skip-scrape` only when `data/scraped_data.json` is already valid.

## Logging demo

```bash
uv run python demo_logging.py
```

## Further reading

- [API_REFERENCE.md](API_REFERENCE.md) — functions and flags
- [TESTING.md](TESTING.md) — running tests with `uv run pytest`
