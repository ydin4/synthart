import pytest
from fastapi.testclient import TestClient
from io import BytesIO
from pathlib import Path
from app.main import app


def test_content_type_validation():
    """Test that only valid audio content types are accepted"""
    client = TestClient(app)
    
    # Test valid audio content type with real audio file
    test_audio_path = Path(__file__).parent / "fixtures" / "audio" / "test_sample_1.wav"
    with open(test_audio_path, "rb") as audio_file:
        files = {"file": ("test.wav", audio_file, "audio/wav")}
        response = client.post("/api/generate", files=files)
        assert response.status_code == 200
    
    # Test invalid content type (should be rejected)
    files = {"file": ("test.txt", BytesIO(b"not audio"), "text/plain")}
    response = client.post("/api/generate", files=files)
    assert response.status_code == 400
    assert "Invalid file type" in response.json()["detail"]
    
    # Test application/octet-stream (should be rejected now)
    files = {"file": ("test.bin", BytesIO(b"fake data"), "application/octet-stream")}
    response = client.post("/api/generate", files=files)
    assert response.status_code == 400
    assert "Invalid file type" in response.json()["detail"]


def test_generation_options_validation():
    """Test that GenerationOptions validates correctly"""
    client = TestClient(app)
    
    test_audio_path = Path(__file__).parent / "fixtures" / "audio" / "test_sample_1.wav"
    
    # Test valid options
    valid_options = '{"variations": 2, "abstraction_level": "abstract", "color_override": "#ff0000"}'
    with open(test_audio_path, "rb") as audio_file:
        files = {"file": ("test.wav", audio_file, "audio/wav")}
        data = {"options": valid_options}
        response = client.post("/api/generate", files=files, data=data)
        assert response.status_code == 200
    
    # Test invalid abstraction_level
    invalid_options = '{"abstraction_level": "invalid_level"}'
    with open(test_audio_path, "rb") as audio_file:
        files = {"file": ("test.wav", audio_file, "audio/wav")}
        data = {"options": invalid_options}
        response = client.post("/api/generate", files=files, data=data)
        assert response.status_code == 400
    
    # Test invalid color format
    invalid_color = '{"color_override": "not-a-hex-color"}'
    with open(test_audio_path, "rb") as audio_file:
        files = {"file": ("test.wav", audio_file, "audio/wav")}
        data = {"options": invalid_color}
        response = client.post("/api/generate", files=files, data=data)
        assert response.status_code == 400


def test_mock_response_variation():
    """Test that responses have variation based on real audio analysis"""
    client = TestClient(app)
    
    test_audio_path = Path(__file__).parent / "fixtures" / "audio" / "test_sample_1.wav"
    options = '{"variations": 3}'
    
    with open(test_audio_path, "rb") as audio_file:
        files = {"file": ("test.wav", audio_file, "audio/wav")}
        data = {"options": options}
        response = client.post("/api/generate", files=files, data=data)
        assert response.status_code == 200
    
    result = response.json()
    assert len(result["images"]) == 3
    
    # Check that images have theme colors and descriptions based on real analysis
    for image in result["images"]:
        assert "theme_color_hex" in image
        assert "prompt_summary" in image
        assert image["theme_color_hex"].startswith("#")
        # Should contain real audio analysis data in prompt summary
        assert any(keyword in image["prompt_summary"].lower() for keyword in ["bpm", "key", "mood"])
