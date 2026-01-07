from pathlib import Path

import numpy as np
import soundfile as sf


def generate_test_audio():
    """Generate synthetic test audio files for testing."""

    # Parameters
    sample_rate = 44100
    duration = 10  # seconds

    # Generate time array
    t = np.linspace(0, duration, int(sample_rate * duration))

    # Test sample 1: C major chord progression at 120 BPM
    # C major (261.63 Hz), F major (349.23 Hz), G major (392.00 Hz), C major
    frequencies_1 = [261.63, 329.63, 392.00]  # C, E, G (C major chord)
    audio_1 = np.sum([np.sin(2 * np.pi * f * t) for f in frequencies_1], axis=0)

    # Add some rhythm (120 BPM = 2 beats per second)
    beat_pattern = np.sin(2 * np.pi * 2 * t) > 0  # 2 Hz beat
    audio_1 = audio_1 * (0.5 + 0.5 * beat_pattern)

    # Normalize
    audio_1 = audio_1 / np.max(np.abs(audio_1)) * 0.8

    # Test sample 2: G minor chord at 90 BPM
    frequencies_2 = [196.00, 233.08, 293.66]  # G, Bb, D (G minor chord)
    audio_2 = np.sum([np.sin(2 * np.pi * f * t) for f in frequencies_2], axis=0)

    # Slower rhythm (90 BPM = 1.5 beats per second)
    beat_pattern_2 = np.sin(2 * np.pi * 1.5 * t) > 0
    audio_2 = audio_2 * (0.5 + 0.5 * beat_pattern_2)

    # Normalize
    audio_2 = audio_2 / np.max(np.abs(audio_2)) * 0.6

    return audio_1, audio_2, sample_rate


if __name__ == "__main__":
    # Generate test audio
    audio_1, audio_2, sr = generate_test_audio()

    # Save files
    fixtures_dir = Path(__file__).parent
    sf.write(fixtures_dir / "test_sample_1.wav", audio_1, sr)
    sf.write(fixtures_dir / "test_sample_2.wav", audio_2, sr)

    print("Generated test audio files:")
    print(f"- test_sample_1.wav: {len(audio_1)/sr:.1f}s, C major, 120 BPM")
    print(f"- test_sample_2.wav: {len(audio_2)/sr:.1f}s, G minor, 90 BPM")
