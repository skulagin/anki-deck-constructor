"""
Audio generation for Romanian vocabulary using gTTS.
"""
import hashlib
from pathlib import Path
from typing import Optional
import config


def get_audio_filename(word_ro: str) -> str:
    """Generate a safe filename for audio based on word hash."""
    # Use hash to handle special characters and long words
    word_hash = hashlib.md5(word_ro.encode('utf-8')).hexdigest()[:12]
    # Also include sanitized word for readability
    safe_word = "".join(c if c.isalnum() else "_" for c in word_ro)[:20]
    return f"{safe_word}_{word_hash}.mp3"


def generate_audio(word_ro: str, force: bool = False) -> Optional[str]:
    """
    Generate audio for a Romanian word/phrase.

    Args:
        word_ro: Romanian text to convert to speech
        force: If True, regenerate even if file exists

    Returns:
        Filename of the generated audio, or None if generation failed
    """
    filename = get_audio_filename(word_ro)
    filepath = config.AUDIO_DIR / filename

    # Skip if already exists
    if filepath.exists() and not force:
        return filename

    try:
        from gtts import gTTS

        tts = gTTS(text=word_ro, lang='ro', slow=False)
        tts.save(str(filepath))
        return filename

    except Exception as e:
        print(f"Audio generation failed for '{word_ro}': {e}")
        return None


def batch_generate_audio(words: list) -> dict:
    """
    Generate audio for a batch of words.

    Args:
        words: List of Romanian words/phrases

    Returns:
        Dictionary mapping word to audio filename
    """
    results = {}
    for i, word in enumerate(words):
        print(f"  Generating audio {i+1}/{len(words)}: {word}")
        filename = generate_audio(word)
        results[word] = filename
    return results


def get_audio_tag(filename: Optional[str]) -> str:
    """
    Generate Anki audio tag for a filename.

    Args:
        filename: Audio filename or None

    Returns:
        Anki audio tag string like [sound:filename.mp3]
    """
    if filename:
        return f"[sound:{filename}]"
    return ""
