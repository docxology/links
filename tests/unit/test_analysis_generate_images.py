"""
Unit tests for the generate_images module.
"""

import os
import json
import pytest
import base64
from unittest.mock import patch, mock_open, MagicMock
from io import BytesIO
from pathlib import Path
from src.analysis.generate_images import (
    load_platform_data, generate_image_prompts, generate_images
)


def test_load_platform_data():
    """Test loading the platform data from a JSON file."""
    # Mock data for the file
    mock_data = '{"title": "Platform", "executive_summary": "Test summary"}'

    # Mock open to return the mock data
    with patch('builtins.open', mock_open(read_data=mock_data)):
        result = load_platform_data("platform.json")

        # Verify expected output
        assert result == {"title": "Platform", "executive_summary": "Test summary"}


def test_generate_image_prompts(sample_platform):
    """Test generating image prompts from the platform."""
    # Call the function
    prompts = generate_image_prompts(sample_platform)

    # Verify expected output format
    assert isinstance(prompts, list)
    assert len(prompts) > 0

    # Verify content - prompts should be strings
    for prompt in prompts:
        assert isinstance(prompt, str)
        assert len(prompt) > 0


def test_generate_images_function_exists():
    """Test that generate_images function exists and uses the configured model."""
    from src.analysis.generate_images import generate_images

    # Verify function exists
    assert callable(generate_images)

    # Verify function can be imported without errors
    assert generate_images is not None


def test_generate_images_uses_configured_model_without_legacy_parameters():
    """IMAGE_MODEL is used; legacy style and hd/standard quality values are gone."""
    import inspect
    from src.analysis.generate_images import generate_images
    from src.utils.config import IMAGE_MODEL

    source = inspect.getsource(generate_images)

    assert "model=IMAGE_MODEL" in source
    assert "style=" not in source
    assert 'quality="hd"' not in source
    assert 'quality="standard"' not in source
    assert "gpt-image-1" not in source
    assert IMAGE_MODEL not in {"gpt-image-1", "dall-e-3"}


@patch("src.analysis.generate_images.OpenAI")
def test_generate_images_raises_on_api_failure(mock_openai):
    """A failing image request surfaces instead of returning an empty list."""
    fake_client = MagicMock()
    fake_client.images.generate.side_effect = RuntimeError("400 Bad Request: model unavailable")
    mock_openai.return_value = fake_client

    with pytest.raises(RuntimeError, match="model unavailable"):
        generate_images(["a prompt"])


@patch("src.analysis.generate_images.time.sleep")
@patch("src.analysis.generate_images.requests.get")
@patch("src.analysis.generate_images.OpenAI")
def test_generate_images_downloads_with_timeout(mock_openai, mock_get, mock_sleep, tmp_path, monkeypatch):
    """Downloading a URL response uses the configured timeout and writes the image."""
    from src.analysis.generate_images import generate_images
    import src.analysis.generate_images as module

    monkeypatch.setattr(module, "IMAGES_OUTPUT_DIR", tmp_path)

    fake_client = MagicMock()
    image_data = MagicMock()
    image_data.b64_json = None
    image_data.url = "https://cdn.example/image.png"
    fake_client.images.generate.return_value.data = [image_data]
    mock_openai.return_value = fake_client

    download = MagicMock()
    download.content = b"image-bytes"
    mock_get.return_value = download

    paths = generate_images(["a prompt"])

    mock_get.assert_called_once_with("https://cdn.example/image.png", timeout=module.REQUEST_TIMEOUT)
    assert paths == [tmp_path / "platform_image_1.png"]
    assert paths[0].read_bytes() == b"image-bytes"


@patch("src.analysis.generate_images.generate_images")
@patch("src.analysis.generate_images.generate_image_prompts")
@patch("src.analysis.generate_images.load_platform_data")
def test_main_fails_when_no_images_generated(mock_load, mock_prompts, mock_generate):
    """Zero generated images fails the stage instead of reporting success."""
    mock_load.return_value = {"executive_summary": "Summary"}
    mock_prompts.return_value = ["prompt"]
    mock_generate.return_value = []

    from src.analysis.generate_images import main

    with pytest.raises(RuntimeError, match="No platform images"):
        main()


@patch('src.analysis.generate_images.load_platform_data')
@patch('src.analysis.generate_images.generate_image_prompts')
@patch('src.analysis.generate_images.generate_images')
def test_main_function(mock_generate, mock_prompts, mock_load):
    """Test the main function of generate_images."""
    # Setup mocks
    mock_load.return_value = {"title": "Platform", "executive_summary": "Test summary"}
    mock_prompts.return_value = ["Test prompt 1", "Test prompt 2"]
    mock_generate.return_value = ["/path/to/image1.png", "/path/to/image2.png"]

    # Call the function
    from src.analysis.generate_images import main
    result = main()

    # Verify functions were called
    mock_load.assert_called_once()
    mock_prompts.assert_called_once_with(mock_load.return_value)
    mock_generate.assert_called_once_with(mock_prompts.return_value)

    # Verify return value is the images directory
    assert "platform_images" in str(result) 