"""Unit tests for essay image failure isolation and summary reporting."""

import json
from unittest.mock import patch

import pytest

from src.analysis import generate_essay_images as gei


def test_main_continues_after_one_essay_fails_and_records_summary(tmp_path, monkeypatch):
    essays_dir = tmp_path / "essays"
    essays_dir.mkdir()
    (essays_dir / "goals_essay.md").write_text("goals", encoding="utf-8")
    (essays_dir / "principles_essay.md").write_text("principles", encoding="utf-8")

    monkeypatch.setattr("src.utils.config.OUTPUT_DIR", tmp_path)

    calls = []

    def fake_generate(essay_file, category, output_dir):
        calls.append(category)
        if category == "goals":
            raise gei.EssayImageGenerationError("prompt JSON invalid", [])
        image_path = output_dir / f"{category}_image_1.png"
        image_path.write_bytes(b"img")
        return [str(image_path)]

    with patch.object(gei, "generate_images_for_essay", side_effect=fake_generate):
        with pytest.raises(RuntimeError, match="goals"):
            gei.main()

    assert calls == ["goals", "principles"]
    summary = json.loads(
        (tmp_path / "essay_images" / "generation_summary.json").read_text(encoding="utf-8")
    )
    assert summary["total_categories"] == 2
    assert summary["categories"]["goals"]["error"] == "prompt JSON invalid"
    assert summary["categories"]["goals"]["images"] == []
    assert summary["categories"]["principles"]["error"] is None
    assert len(summary["categories"]["principles"]["images"]) == 1


def test_generate_images_for_essay_reports_partial_images_on_failure(tmp_path):
    essay_file = tmp_path / "principles_essay.md"
    essay_file.write_text("essay", encoding="utf-8")
    first_image = str(tmp_path / "principles_image_1.png")

    with patch.object(
        gei, "extract_image_prompts_from_essay", return_value=["prompt 1", "prompt 2"]
    ), patch.object(
        gei,
        "generate_image",
        side_effect=[first_image, RuntimeError("download failed")],
    ):
        with pytest.raises(gei.EssayImageGenerationError) as exc_info:
            gei.generate_images_for_essay(essay_file, "principles", tmp_path)

    assert exc_info.value.images == [first_image]
    assert "download failed" in str(exc_info.value)
