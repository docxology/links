# Links Analysis Pipeline

Links is a Python pipeline that takes URL metadata through collection, organization and document rendering. It includes a standalone local organizer for grouping JSON records by keywords and a broader workflow with external collection and model-backed stages.

- [Documentation index](docs/README.md)
- [User guide](docs/USER_GUIDE.md)
- [Software methods manuscript](docs/manuscript/README.md)
- [Offline fixture and testing](docs/TESTING.md)
- [Citation metadata](CITATION.cff) and [MIT license](LICENSE)

## Install and run

Requires Python 3.12+ and [uv](https://docs.astral.sh/uv/).

```bash
uv sync --locked --extra dev
cp .env.example .env   # set OPENAI_API_KEY for model-backed stages
uv run python -m src.main
```

Run the offline test suite with `uv run --locked pytest -q`. For the
standalone local organizer, environment variables, CLI shortcuts, and output
paths, see the [user guide](docs/USER_GUIDE.md#install-and-run) and
[testing guide](docs/TESTING.md).
