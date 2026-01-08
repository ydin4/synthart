import pytest
from fastapi.testclient import TestClient
from io import BytesIO
from app.main import app

client = TestClient(app)

def test_content_type_validation():
    """Test that only valid audio content types are accepted"""
    
    # Test valid audio content type
    audio_data = b"fake audio data"
    files = {"file": ("test.mp3", BytesIO(audio_data), "audio/mpeg")}
    response = client.post("/api/generate", files=files)
    assert response.status_code == 200
    
    # Test invalid content type (should be rejected)
    files = {"file": ("test.txt", BytesIO(b"not audio"), "text/plain")}
    response = client.post("/api/generate", files=files)
    assert response.status_code == 400
    assert "Invalid file type" in response.json()["detail"]
    
    # Test application/octet-stream (should be rejected now)
    files = {"file": ("test.bin", BytesIO(audio_data), "application/octet-stream")}
    response = client.post("/api/generate", files=files)
    assert response.status_code == 400
    assert "Invalid file type" in response.json()["detail"]

def test_generation_options_validation():
    """Test that GenerationOptions validates correctly"""
    
    audio_data = b"fake audio data"
    files = {"file": ("test.mp3", BytesIO(audio_data), "audio/mpeg")}
    
    # Test valid options
    valid_options = '{"variations": 2, "abstraction_level": "abstract", "color_override": "#ff0000"}'
    data = {"options": valid_options}
    response = client.post("/api/generate", files=files, data=data)
    assert response.status_code == 200
    
    # Test invalid abstraction_level
    invalid_options = '{"abstraction_level": "invalid_level"}'
    data = {"options": invalid_options}
    response = client.post("/api/generate", files=files, data=data)
    assert response.status_code == 400
    
    # Test invalid color format
    invalid_color = '{"color_override": "not-a-hex-color"}'
    data = {"options": invalid_color}
    response = client.post("/api/generate", files=files, data=data)
    assert response.status_code == 400

def test_mock_response_variation():
    """Test that mock responses have variation"""
    
    audio_data = b"fake audio data"
    files = {"file": ("test.mp3", BytesIO(audio_data), "audio/mpeg")}
    options = '{"variations": 3}'
    data = {"options": options}
    
    response = client.post("/api/generate", files=files, data=data)
    assert response.status_code == 200
    
    result = response.json()
    assert len(result["images"]) == 3
    
    # Check that images have different theme colors and descriptions
    colors = [img["theme_color_hex"] for img in result["images"]]
    descriptions = [img["prompt_summary"] for img in result["images"]]
    
    # Should have at least some variation (not all identical)
    assert len(set(colors)) > 1 or len(set(descriptions)) > 1
