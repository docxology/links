"""Unit tests for the generate_essays module (no API calls)."""

from unittest.mock import patch

import pytest

from src.analysis import generate_essays as ge


def test_generate_category_essay_raises_on_llm_failure(tmp_path):
    """A failing chat client raises and no error text is written as essay content."""
    with patch.object(ge, "get_client", side_effect=RuntimeError("429 rate limit")):
        with pytest.raises(RuntimeError, match="429 rate limit"):
            ge.generate_category_essay(
                "principles",
                [{"title": "p", "content": "c"}],
                tmp_path,
            )

    assert not (tmp_path / "principles_essay.md").exists()
