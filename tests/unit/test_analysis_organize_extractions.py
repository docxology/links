"""
Unit tests for the organize_extractions module.
"""

import pytest

from src.analysis.organize_extractions import (
    create_compiled_structure,
    create_site_specific_structure,
)


def _document(url, categories):
    return {
        "url": url,
        "title": "Title",
        "status": "success",
        "categories": categories,
    }


def test_create_site_specific_structure_rejects_unknown_category_without_partial_output(tmp_path):
    data = {
        "politics": [
            _document(
                "https://a",
                {
                    "principles": [{"title": "p", "content": "c"}],
                    "bogus": [{"title": "b", "content": "b"}],
                },
            )
        ]
    }

    with pytest.raises(ValueError, match="bogus"):
        create_site_specific_structure(data, tmp_path)

    assert not (tmp_path / "site_specific").exists()


def test_main_rejects_unknown_category_before_writing_any_tree(tmp_path, monkeypatch):
    import json

    from src.analysis import organize_extractions as oe

    extracted = tmp_path / "extracted_concepts.json"
    extracted.write_text(
        json.dumps(
            {
                "politics": [
                    _document(
                        "https://a",
                        {
                            "principles": [{"title": "p", "content": "c"}],
                            "bogus": [{"title": "b", "content": "b"}],
                        },
                    )
                ]
            }
        ),
        encoding="utf-8",
    )
    output_dir = tmp_path / "output"
    output_dir.mkdir()

    monkeypatch.setattr("src.utils.config.EXTRACTED_CONCEPTS_PATH", extracted)
    monkeypatch.setattr("src.utils.config.OUTPUT_DIR", output_dir)

    with pytest.raises(ValueError, match="bogus"):
        oe.main()

    assert not any(output_dir.rglob("*"))


def test_create_compiled_structure_rejects_unknown_category_without_partial_output(tmp_path):
    data = {
        "politics": [_document("https://a", {"principles": [{"title": "p", "content": "c"}]})],
        "education": [
            _document(
                "https://b",
                {
                    "principles": [{"title": "p2", "content": "c"}],
                    "unknown_category": [{"title": "u", "content": "c"}],
                },
            )
        ],
    }

    with pytest.raises(ValueError, match="unknown_category") as exc_info:
        create_compiled_structure(data, tmp_path)

    assert "https://b" in str(exc_info.value)
    assert not (tmp_path / "compiled").exists()


def test_create_compiled_structure_writes_all_valid_categories(tmp_path):
    data = {
        "politics": [
            _document(
                "https://a",
                {
                    "principles": [{"title": "p", "content": "c"}],
                    "policies": [{"title": "pol", "content": "c"}],
                    "values": [{"title": "v", "content": "c"}],
                    "goals": [{"title": "g", "content": "c"}],
                },
            )
        ]
    }

    compiled_dir = create_compiled_structure(data, tmp_path)

    for name in ("principles", "policies", "values", "goals"):
        assert (compiled_dir / f"{name}.json").exists()
        assert (compiled_dir / f"{name}_summary.txt").exists()
