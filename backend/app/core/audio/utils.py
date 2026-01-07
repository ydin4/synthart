import hashlib
import logging
import os
from pathlib import Path
from typing import Optional, Tuple

import magic

logger = logging.getLogger(__name__)

# Supported audio MIME types
SUPPORTED_AUDIO_TYPES = {
    "audio/mpeg",  # MP3
    "audio/wav",  # WAV
    "audio/x-wav",  # WAV (alternative)
    "audio/flac",  # FLAC
    "audio/ogg",  # OGG
    "audio/aac",  # AAC
    "audio/mp4",  # M4A/AAC
}

# Maximum file size (20MB)
MAX_FILE_SIZE = 20 * 1024 * 1024

# Maximum duration (4 minutes in seconds)
MAX_DURATION = 4 * 60


def validate_audio_file(file_path: Path) -> Tuple[bool, Optional[str]]:
    """
    Validate an audio file for format, size, and basic properties.

    Args:
        file_path: Path to the audio file

    Returns:
        Tuple of (is_valid, error_message)
    """
    try:
        # Check if file exists
        if not file_path.exists():
            return False, "File does not exist"

        # Check file size
        file_size = file_path.stat().st_size
        if file_size > MAX_FILE_SIZE:
            return (
                False,
                f"File size ({file_size} bytes) exceeds maximum ({MAX_FILE_SIZE} bytes)",
            )

        if file_size == 0:
            return False, "File is empty"

        # Check MIME type using python-magic
        mime_type = magic.from_file(str(file_path), mime=True)
        if mime_type not in SUPPORTED_AUDIO_TYPES:
            return False, f"Unsupported audio format: {mime_type}"

        # Additional validation: try to load a small portion with librosa
        try:
            import librosa

            # Load just the first second to verify it's actually audio
            librosa.load(str(file_path), sr=None, duration=1.0)
        except Exception as e:
            return False, f"File appears corrupted or is not valid audio: {str(e)}"

        return True, None

    except Exception as e:
        logger.error(f"Error validating audio file {file_path}: {e}")
        return False, f"Validation error: {str(e)}"


def calculate_file_fingerprint(file_path: Path) -> str:
    """
    Calculate SHA256 hash of file contents for caching and deduplication.

    Args:
        file_path: Path to the file

    Returns:
        SHA256 hash as hexadecimal string
    """
    sha256_hash = hashlib.sha256()

    try:
        with open(file_path, "rb") as f:
            # Read file in chunks to handle large files efficiently
            for chunk in iter(lambda: f.read(4096), b""):
                sha256_hash.update(chunk)

        return sha256_hash.hexdigest()

    except Exception as e:
        logger.error(f"Error calculating fingerprint for {file_path}: {e}")
        raise


def get_audio_format_from_mime(mime_type: str) -> Optional[str]:
    """
    Convert MIME type to audio format string.

    Args:
        mime_type: MIME type string

    Returns:
        Audio format string or None if unsupported
    """
    mime_to_format = {
        "audio/mpeg": "mp3",
        "audio/wav": "wav",
        "audio/x-wav": "wav",
        "audio/flac": "flac",
        "audio/ogg": "ogg",
        "audio/aac": "aac",
        "audio/mp4": "aac",
    }

    return mime_to_format.get(mime_type)


def create_temp_directory(base_dir: Optional[Path] = None) -> Path:
    """
    Create a temporary directory for processing.

    Args:
        base_dir: Base directory for temp files (defaults to system temp)

    Returns:
        Path to created temporary directory
    """
    import tempfile
    import uuid

    if base_dir is None:
        base_dir = Path(tempfile.gettempdir())

    temp_dir = base_dir / f"synthart_{uuid.uuid4().hex[:8]}"
    temp_dir.mkdir(parents=True, exist_ok=True)

    return temp_dir


def cleanup_temp_directory(temp_dir: Path) -> None:
    """
    Clean up temporary directory and all its contents.

    Args:
        temp_dir: Path to temporary directory to remove
    """
    try:
        import shutil

        if temp_dir.exists():
            shutil.rmtree(temp_dir)
            logger.info(f"Cleaned up temporary directory: {temp_dir}")
    except Exception as e:
        logger.error(f"Error cleaning up temporary directory {temp_dir}: {e}")
