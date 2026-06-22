"""
Progress management for incremental deck generation.
Saves state to JSON to allow resuming after interruptions.
"""
import json
from pathlib import Path
from datetime import datetime
from typing import Optional
import config


def load_progress() -> dict:
    """
    Load progress from JSON file.

    Returns:
        Progress dictionary with processed words and metadata
    """
    if config.PROGRESS_FILE.exists():
        try:
            with open(config.PROGRESS_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError) as e:
            print(f"Warning: Could not load progress file: {e}")

    # Return empty progress structure
    return {
        "version": "1.0",
        "created_at": datetime.now().isoformat(),
        "last_updated": datetime.now().isoformat(),
        "total_processed": 0,
        "cards": {},  # word_ro -> card data
        "audio_files": [],  # List of generated audio files
        "image_files": [],  # List of fetched image files
        "errors": []  # List of words that failed processing
    }


def save_progress(progress: dict) -> None:
    """
    Save progress to JSON file.

    Args:
        progress: Progress dictionary to save
    """
    progress["last_updated"] = datetime.now().isoformat()

    try:
        with open(config.PROGRESS_FILE, 'w', encoding='utf-8') as f:
            json.dump(progress, f, ensure_ascii=False, indent=2)
    except IOError as e:
        print(f"Error saving progress: {e}")


def add_card_to_progress(progress: dict, card_data: dict) -> None:
    """
    Add a processed card to progress.

    Args:
        progress: Progress dictionary
        card_data: Card data dictionary
    """
    word_ro = card_data.get("word_ro", "")
    if word_ro:
        progress["cards"][word_ro] = card_data
        progress["total_processed"] = len(progress["cards"])


def is_word_processed(progress: dict, word_ro: str) -> bool:
    """
    Check if a word has already been processed.

    Args:
        progress: Progress dictionary
        word_ro: Romanian word to check

    Returns:
        True if word is already in progress
    """
    return word_ro in progress.get("cards", {})


def get_processed_count(progress: dict) -> int:
    """Get the number of processed words."""
    return len(progress.get("cards", {}))


def get_all_cards(progress: dict) -> list:
    """
    Get all processed cards as a list.

    Returns:
        List of card data dictionaries
    """
    return list(progress.get("cards", {}).values())


def add_error(progress: dict, word_ro: str, error: str) -> None:
    """
    Record a processing error.

    Args:
        progress: Progress dictionary
        word_ro: Word that failed
        error: Error message
    """
    progress.setdefault("errors", []).append({
        "word": word_ro,
        "error": error,
        "timestamp": datetime.now().isoformat()
    })


def get_statistics(progress: dict) -> dict:
    """
    Get processing statistics.

    Returns:
        Dictionary with stats
    """
    cards = progress.get("cards", {})
    return {
        "total_processed": len(cards),
        "audio_generated": len([c for c in cards.values() if c.get("audio_file")]),
        "images_fetched": len([c for c in cards.values() if c.get("image_file")]),
        "errors": len(progress.get("errors", [])),
        "last_updated": progress.get("last_updated", "Never")
    }


def clear_progress() -> None:
    """Clear all progress data."""
    if config.PROGRESS_FILE.exists():
        config.PROGRESS_FILE.unlink()
    print("Progress cleared.")
