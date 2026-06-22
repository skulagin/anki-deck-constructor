"""
Configuration for Romanian Anki Deck Generator
Loads settings from .env file using python-dotenv
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
BASE_DIR = Path(__file__).parent
load_dotenv(BASE_DIR / ".env")


def get_bool(key: str, default: bool = False) -> bool:
    """Get boolean value from environment variable."""
    value = os.getenv(key, str(default)).lower()
    return value in ("true", "1", "yes", "on")


def get_float(key: str, default: float) -> float:
    """Get float value from environment variable."""
    try:
        return float(os.getenv(key, default))
    except (TypeError, ValueError):
        return default


def get_int(key: str, default: int) -> int:
    """Get integer value from environment variable."""
    try:
        return int(os.getenv(key, default))
    except (TypeError, ValueError):
        return default


# ===========================================
# API Configuration
# ===========================================

# OpenRouter API (for AI enrichment)
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "")
OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"

# Model for AI enrichment
MODEL_NAME = os.getenv("MODEL_NAME", "google/gemini-2.0-flash-001")

# ===========================================
# Paths
# ===========================================

OUTPUT_DIR = BASE_DIR / "output"
AUDIO_DIR = OUTPUT_DIR / "audio"
IMAGES_DIR = OUTPUT_DIR / "images"
PROGRESS_FILE = OUTPUT_DIR / "progress.json"

# ===========================================
# Deck Settings
# ===========================================

DECK_NAME = os.getenv("DECK_NAME", "Romanian Frequency")
TOTAL_WORDS = get_int("TOTAL_WORDS", 5000)
WORDS_PER_SUBDECK = get_int("WORDS_PER_SUBDECK", 1000)
BATCH_SIZE = get_int("BATCH_SIZE", 10)

# Output file name (derived from deck name)
DECK_OUTPUT = OUTPUT_DIR / f"{DECK_NAME.lower().replace(' ', '_')}.apkg"

# ===========================================
# Rate Limiting
# ===========================================

# Delay between API requests (seconds)
AI_REQUEST_DELAY = get_float("AI_REQUEST_DELAY", 0.5)
IMAGE_REQUEST_DELAY = get_float("IMAGE_REQUEST_DELAY", 0.3)

# ===========================================
# Image Settings
# ===========================================

# Maximum image dimension (width or height) in pixels
MAX_IMAGE_SIZE = get_int("MAX_IMAGE_SIZE", 500)

# Number of image URLs to try before giving up
IMAGE_RETRY_COUNT = get_int("IMAGE_RETRY_COUNT", 3)

# ===========================================
# Optional Features
# ===========================================

SKIP_IMAGES = get_bool("SKIP_IMAGES", False)
SKIP_AUDIO = get_bool("SKIP_AUDIO", False)

# ===========================================
# Anki Model/Deck IDs (must be unique, generated once)
# ===========================================

MODEL_ID = 1607392319
DECK_ID_BASE = 2059400110

# ===========================================
# Create directories on import
# ===========================================

OUTPUT_DIR.mkdir(exist_ok=True)
AUDIO_DIR.mkdir(exist_ok=True)
IMAGES_DIR.mkdir(exist_ok=True)


def validate_config() -> list:
    """
    Validate configuration and return list of warnings/errors.

    Returns:
        List of warning messages (empty if all OK)
    """
    warnings = []

    if not OPENROUTER_API_KEY:
        warnings.append("OPENROUTER_API_KEY not set - AI enrichment will use fallback data")

    return warnings


def print_config():
    """Print current configuration for debugging."""
    print("=" * 50)
    print("CONFIGURATION")
    print("=" * 50)
    print(f"Deck Name: {DECK_NAME}")
    print(f"Model: {MODEL_NAME}")
    print(f"Total Words: {TOTAL_WORDS}")
    print(f"Words per Subdeck: {WORDS_PER_SUBDECK}")
    print(f"Output: {DECK_OUTPUT}")
    print(f"OpenRouter API: {'configured' if OPENROUTER_API_KEY else 'NOT SET'}")
    print(f"Max Image Size: {MAX_IMAGE_SIZE}px")
    print(f"Skip Images: {SKIP_IMAGES}")
    print(f"Skip Audio: {SKIP_AUDIO}")
    print("=" * 50)
