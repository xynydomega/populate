"""Test suite for P0 Kokoro TTS integration."""

import pytest
from pathlib import Path
import wave
from tts import kokoro_available, list_kokoro_voices, synthesize_kokoro, list_voices, split_sentences


def test_kokoro_availability():
    """Test that Kokoro availability check works."""
    available = kokoro_available()
    if available:
        assert isinstance(available, bool)
        pipeline = __import__('book_reader.tts', fromlist=['_get_kokoro_pipeline'])._get_kokoro_pipeline()
        assert pipeline is not None
    else:
        assert isinstance(available, bool)


def test_list_kokoro_voices():
    """Test listing Kokoro voices."""
    voices = list_kokoro_voices()
    if kokoro_available():
        assert isinstance(voices, dict)
        assert all(k.startswith('kokoro-') for k in voices.keys())
        assert any('male' in v.lower() or 'female' in v.lower() for v in voices.values())
        voices_list = list_kokoro_voices().keys()
        assert 'kokoro-am-male' in voices_list or 'kokoro-af-male' in voices_list
    else:
        assert voices == {}


def test_kokoro_voice_routing():
    """Test that Kokoro- prefixed voices route to Kokoro backend."""
    all_voices = list_voices()
    kokoro_voices = [v for v in all_voices if v.startswith('kokoro-')]
    expected_voices = ['kokoro-am-male', 'kokoro-af-male', 'kokoro-bf-female']
    for vk in expected_voices:
        assert vk in all_voices or vk in kokoro_voices


def test_kokoro_synthesis_basic():
    """Test basic Kokoro TTS synthesis with short text."""
    if not kokoro_available():
        pytest.skip("Kokoro backend not available")

    test_text = "Hello world, this is a test."
    try:
        audio_data = synthesize_kokoro(test_text, "kokoro-am-male", length_scale=1.0)
    except Exception as e:
        pytest.fail(f"Kokoro synthesis failed: {e}")

    assert isinstance(audio_data, bytes)
    assert len(audio_data) > 0

    # Validate WAV format
    try:
        with wave.open(io.BytesIO(audio_data), 'rb') as wav:
            assert wav.getnchannels() == 1  # Mono
            assert wav.getsampwidth() == 2  # 16-bit
            assert wav.getframerate() in [24000, 22050]  # Common Kokoro rates
            num_frames = wav.getnframes()
            assert num_frames > 100  # At least some audio
    except wave.Error as e:
        pytest.fail(f"Invalid WAV format: {e}")


def test_kokoro_synthesis_with_piper_coexistence():
    """Test that Kokoro and Piper voices coexist without conflicts."""
    all_voices = list_voices()
    kokoro_count = sum(1 for v in all_voices if v.startswith('kokoro-'))
    piper_count = sum(1 for v in all_voices if v.startswith('en_US-'))

    # Both backends should be present
    assert kokoro_count > 0 or kokoro_available() is False
    assert piper_count > 0  # Piper should always work if voices exist


def test_kokoro_sentence_splitting():
    """Test that sentence splitting works with Kokoro-prefixed text."""
    # Kokoro backend should use same sentence splitter
    sentences = split_sentences("Hello! How are you? This is a test.")
    assert isinstance(sentences, list)
    assert len(sentences) >= 3  # At least three sentences
    assert all(isinstance(s, str) and len(s) > 0 for s in sentences)


def test_kokoro_error_handling():
    """Test error handling for invalid Kokoro voices."""
    if kokoro_available():
        with pytest.raises(ValueError, match="Unknown Kokoro voice"):
            synthesize_kokoro("test", "kokoro-invalid-voice")
    else:
        # If kokoro not available, should raise appropriate error
        with pytest.raises(ValueError, match="Kokoro TTS backend is not available"):
            synthesize_kokoro("test", "kokoro-am-male")
