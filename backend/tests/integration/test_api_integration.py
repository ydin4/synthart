import pytest
from fastapi.testclient import TestClient
from pathlib import Path

from app.main import app


def test_generate_with_real_audio():
    """Test generate endpoint with real audio file."""
    client = TestClient(app)
    test_audio_path = Path(__file__).parent.parent / "fixtures" / "audio" / "test_sample_1.wav"
    
    with open(test_audio_path, "rb") as audio_file:
        response = client.post(
            "/api/generate",
            files={"file": ("test.wav", audio_file, "audio/wav")},
            data={"lyrics": "test lyrics"}
        )
    
    assert response.status_code == 200
    data = response.json()
    
    # Validate response structure
    assert "request_id" in data
    assert "status" in data
    assert "images" in data
    assert len(data["images"]) == 3  # default variations
    
    # Validate image structure
    for image in data["images"]:
        assert "id" in image
        assert "base64" in image
        assert "prompt_summary" in image
        assert "theme_color_hex" in image
        assert image["theme_color_hex"].startswith("#")


def test_generate_with_invalid_file():
    """Test generate endpoint with invalid file type."""
    client = TestClient(app)
    response = client.post(
        "/api/generate",
        files={"file": ("test.txt", b"not audio", "text/plain")}
    )
    
    assert response.status_code == 400
    assert "Invalid file type" in response.json()["detail"]


def test_generate_with_options():
    """Test generate endpoint with custom options."""
    client = TestClient(app)
    test_audio_path = Path(__file__).parent.parent / "fixtures" / "audio" / "test_sample_1.wav"
    options = '{"variations": 2, "abstraction_level": "abstract"}'
    
    with open(test_audio_path, "rb") as audio_file:
        response = client.post(
            "/api/generate",
            files={"file": ("test.wav", audio_file, "audio/wav")},
            data={"options": options}
        )
    
    assert response.status_code == 200
    data = response.json()
    assert len(data["images"]) == 2  # custom variations count


def test_generate_with_invalid_options():
    """Test generate endpoint with invalid options JSON."""
    client = TestClient(app)
    test_audio_path = Path(__file__).parent.parent / "fixtures" / "audio" / "test_sample_1.wav"
    
    with open(test_audio_path, "rb") as audio_file:
        response = client.post(
            "/api/generate",
            files={"file": ("test.wav", audio_file, "audio/wav")},
            data={"options": "invalid json"}
        )
    
    assert response.status_code == 400
    assert "Invalid options JSON" in response.json()["detail"]
