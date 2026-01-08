import pytest
from fastapi.testclient import TestClient
from pathlib import Path
from unittest.mock import patch, AsyncMock, MagicMock

from app.main import app
from tests.mocks.audio_pipeline import MockAudioProcessingPipeline


@patch.dict('os.environ', {'OPENAI_API_KEY': 'test-key'})
@patch('httpx.AsyncClient')
@patch('app.core.openai_client.AsyncOpenAI')
@patch('app.api.generate.AudioProcessingPipeline', MockAudioProcessingPipeline)
def test_generate_with_real_audio(mock_openai_class, mock_httpx):
    """Test generate endpoint with real audio file and mocked OpenAI."""
    # Setup OpenAI mock
    mock_client = AsyncMock()
    mock_openai_class.return_value = mock_client
    mock_response = MagicMock()
    mock_response.data = [MagicMock()]
    mock_response.data[0].url = "https://example.com/image.png"
    mock_client.images.generate.return_value = mock_response
    
    # Setup HTTP client mock for image download
    mock_http_client = AsyncMock()
    mock_httpx.return_value.__aenter__.return_value = mock_http_client
    mock_http_response = AsyncMock()
    mock_http_response.content = b"fake_image_data"
    mock_http_client.get.return_value = mock_http_response
    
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
        assert image["base64"].startswith("data:image/png;base64,")


def test_generate_with_invalid_file():
    """Test generate endpoint with invalid file type."""
    client = TestClient(app)
    response = client.post(
        "/api/generate",
        files={"file": ("test.txt", b"not audio", "text/plain")}
    )
    
    assert response.status_code == 400
    assert "Invalid file type" in response.json()["detail"]


@patch.dict('os.environ', {'OPENAI_API_KEY': 'test-key'})
@patch('httpx.AsyncClient')
@patch('app.core.openai_client.AsyncOpenAI')
@patch('app.api.generate.AudioProcessingPipeline', MockAudioProcessingPipeline)
def test_generate_with_options(mock_openai_class, mock_httpx):
    """Test generate endpoint with custom options and mocked OpenAI."""
    # Setup OpenAI mock
    mock_client = AsyncMock()
    mock_openai_class.return_value = mock_client
    mock_response = MagicMock()
    mock_response.data = [MagicMock()]
    mock_response.data[0].url = "https://example.com/image.png"
    mock_client.images.generate.return_value = mock_response
    
    # Setup HTTP client mock for image download
    mock_http_client = AsyncMock()
    mock_httpx.return_value.__aenter__.return_value = mock_http_client
    mock_http_response = AsyncMock()
    mock_http_response.content = b"fake_image_data"
    mock_http_client.get.return_value = mock_http_response
    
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


@patch.dict('os.environ', {'OPENAI_API_KEY': 'test-key'})
@patch('app.core.openai_client.AsyncOpenAI')
@patch('app.api.generate.AudioProcessingPipeline', MockAudioProcessingPipeline)
def test_generate_with_openai_failure(mock_openai_class):
    """Test generate endpoint with OpenAI API failure (should fallback to mock)."""
    # Setup OpenAI mock to fail
    mock_client = AsyncMock()
    mock_openai_class.return_value = mock_client
    mock_client.images.generate.side_effect = Exception("OpenAI API Error")
    
    client = TestClient(app)
    test_audio_path = Path(__file__).parent.parent / "fixtures" / "audio" / "test_sample_1.wav"
    
    with open(test_audio_path, "rb") as audio_file:
        response = client.post(
            "/api/generate",
            files={"file": ("test.wav", audio_file, "audio/wav")},
            data={"lyrics": "test lyrics"}
        )
    
    # Should still return 200 with fallback mock images
    assert response.status_code == 200
    data = response.json()
    assert "images" in data
    assert len(data["images"]) == 3
