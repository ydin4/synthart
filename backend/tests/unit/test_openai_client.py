import pytest
import uuid
from unittest.mock import AsyncMock, patch, MagicMock

from app.core.openai_client import OpenAIImageService
from app.models.creative_intent import CreativeIntent, DominantInstrument


@pytest.fixture
def sample_creative_intent():
    """Create a sample CreativeIntent for testing."""
    return CreativeIntent(
        id=uuid.uuid4(),
        tempo_bpm=120.0,
        key="C",
        mode="major",
        energy=0.7,
        spectral_brightness=0.6,
        dominant_instruments=[
            DominantInstrument(name="piano", score=0.8),
            DominantInstrument(name="guitar", score=0.6)
        ],
        mood="happy",
        lyric_keywords=["love", "joy"],
        color_theme="warm",
        palette=["#ff6b6b", "#4ecdc4", "#45b7d1"],
        abstraction="stylized",
        prompt_seed=42
    )


@pytest.fixture
def mock_openai_response():
    """Mock OpenAI API response."""
    mock_response = MagicMock()
    mock_response.data = [MagicMock()]
    mock_response.data[0].url = "https://example.com/image.png"
    return mock_response


@pytest.fixture
def mock_openai_setup(mock_openai_response):
    """Setup complete OpenAI mocking with HTTP client."""
    with patch('app.core.openai_client.AsyncOpenAI') as mock_openai_class, \
         patch('httpx.AsyncClient') as mock_httpx:
        
        # Setup OpenAI mock
        mock_client = AsyncMock()
        mock_openai_class.return_value = mock_client
        mock_client.images.generate.return_value = mock_openai_response
        
        # Setup HTTP client mock for image download
        mock_http_client = AsyncMock()
        mock_httpx.return_value.__aenter__.return_value = mock_http_client
        mock_http_response = AsyncMock()
        mock_http_response.content = b"fake_image_data"
        mock_http_client.get.return_value = mock_http_response
        
        yield {
            'openai_class': mock_openai_class,
            'client': mock_client,
            'httpx': mock_httpx
        }


class TestOpenAIImageService:
    """Test cases for OpenAI image generation service."""

    @patch.dict('os.environ', {'OPENAI_API_KEY': 'test-key'})
    def test_init_with_api_key(self):
        """Test service initialization with valid API key."""
        service = OpenAIImageService()
        assert service.client is not None

    @patch.dict('os.environ', {}, clear=True)
    def test_init_without_api_key(self):
        """Test service initialization fails without API key."""
        with pytest.raises(ValueError, match="OPENAI_API_KEY environment variable is required"):
            OpenAIImageService()

    @patch.dict('os.environ', {'OPENAI_API_KEY': 'test-key'})
    @pytest.mark.asyncio
    async def test_generate_images_success(self, mock_openai_setup, sample_creative_intent):
        """Test successful image generation."""
        service = OpenAIImageService()
        
        # Test image generation
        images = await service.generate_images(
            prompt="test prompt",
            creative_intent=sample_creative_intent,
            num_variations=1
        )
        
        assert len(images) == 1
        assert images[0].base64.startswith("data:image/png;base64,")
        assert images[0].theme_color_hex == "#ff6b6b"
        assert "C major" in images[0].prompt_summary
        assert "120 BPM" in images[0].prompt_summary

    @patch.dict('os.environ', {'OPENAI_API_KEY': 'test-key'})
    @patch('app.core.openai_client.AsyncOpenAI')
    @pytest.mark.asyncio
    async def test_generate_images_api_error(self, mock_openai_class, sample_creative_intent):
        """Test handling of OpenAI API errors."""
        mock_client = AsyncMock()
        mock_openai_class.return_value = mock_client
        mock_client.images.generate.side_effect = Exception("API Error")
        
        service = OpenAIImageService()
        
        with pytest.raises(Exception, match="API Error"):
            await service.generate_images(
                prompt="test prompt",
                creative_intent=sample_creative_intent,
                num_variations=1
            )

    @patch.dict('os.environ', {'OPENAI_API_KEY': 'test-key'})
    @pytest.mark.asyncio
    async def test_generate_multiple_variations(self, mock_openai_setup, sample_creative_intent):
        """Test generating multiple image variations."""
        service = OpenAIImageService()
        
        # Test multiple variations
        images = await service.generate_images(
            prompt="test prompt",
            creative_intent=sample_creative_intent,
            num_variations=3
        )
        
        assert len(images) == 3
        # Should make 3 API calls for 3 variations (DALL-E 3 limitation)
        assert mock_openai_setup['client'].images.generate.call_count == 3
