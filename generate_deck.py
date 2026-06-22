#!/usr/bin/env python3
"""
Romanian Anki Deck Generator

Main script for generating a frequency-based Romanian vocabulary Anki deck.
Supports incremental processing with progress saving.

Usage:
    python generate_deck.py [--test] [--count N] [--clear-progress] [--check-apis]

Options:
    --test           Generate a test deck with first 10 words
    --count N        Process N words (default: all available)
    --clear-progress Clear saved progress and start fresh
    --check-apis     Test API connections and exit

Environment variables (set in .env file):
    OPENROUTER_API_KEY  - Required for AI enrichment
    MODEL_NAME          - AI model to use (default: google/gemini-2.0-flash-001)
    DECK_NAME           - Name of the Anki deck
"""

import argparse
import sys
from typing import List

import config
import frequency_list
import ai_enrichment
import audio_generator
import image_fetcher
import progress_manager
import deck_builder


def process_word(word_data: tuple) -> dict:
    """
    Process a single word: enrich with AI, generate audio, fetch image.

    Args:
        word_data: Tuple of (word_ro, basic_translation, part_of_speech)

    Returns:
        Complete card data dictionary
    """
    word_ro, basic_translation, part_of_speech = word_data

    # Step 1: AI enrichment (includes image_query generation)
    print(f"  [AI] Enriching '{word_ro}'...")
    enriched = ai_enrichment.enrich_word(word_ro, basic_translation, part_of_speech)

    # Step 2: Generate audio
    if not config.SKIP_AUDIO:
        print(f"  [Audio] Generating audio...")
        audio_file = audio_generator.generate_audio(word_ro)
        enriched["audio_file"] = audio_file
    else:
        enriched["audio_file"] = None

    # Step 3: Fetch image using AI-generated query
    if not config.SKIP_IMAGES:
        image_query = enriched.get("image_query", basic_translation)
        print(f"  [Image] Searching: '{image_query}'")
        image_file = image_fetcher.fetch_image_with_fallback(
            word_ro,
            image_query,
            enriched.get("word_en", basic_translation)
        )
        enriched["image_file"] = image_file
    else:
        enriched["image_file"] = None

    return enriched


def process_batch(
    words: List[tuple],
    progress: dict
) -> List[dict]:
    """
    Process a batch of words, skipping already processed ones.

    Args:
        words: List of word tuples
        progress: Progress dictionary

    Returns:
        List of processed card data
    """
    results = []
    newly_processed = 0

    for i, word_data in enumerate(words):
        word_ro = word_data[0]

        # Skip if already processed
        if progress_manager.is_word_processed(progress, word_ro):
            print(f"[{i+1}/{len(words)}] Skipping '{word_ro}' (already processed)")
            results.append(progress["cards"][word_ro])
            continue

        print(f"[{i+1}/{len(words)}] Processing: {word_ro}")

        try:
            card_data = process_word(word_data)
            progress_manager.add_card_to_progress(progress, card_data)
            results.append(card_data)
            newly_processed += 1

            # Save progress periodically
            if newly_processed % config.BATCH_SIZE == 0:
                print(f"  [Save] Saving progress ({progress_manager.get_processed_count(progress)} cards)...")
                progress_manager.save_progress(progress)

        except Exception as e:
            print(f"  [Error] Failed to process '{word_ro}': {e}")
            progress_manager.add_error(progress, word_ro, str(e))

    # Final save
    if newly_processed > 0:
        progress_manager.save_progress(progress)

    return results


def check_api_connections():
    """Test API connection and print status."""
    print("\n" + "=" * 60)
    print("API CONNECTION TEST")
    print("=" * 60 + "\n")

    config.print_config()
    print()

    print("Testing OpenRouter API...")
    ai_ok = ai_enrichment.test_api_connection()

    print("\n" + "-" * 40)
    print("Summary:")
    print(f"  OpenRouter: {'OK' if ai_ok else 'FAILED'}")
    print(f"  Images: DuckDuckGo (no API key needed)")
    print(f"  Audio: Google TTS (no API key needed)")
    print("-" * 40 + "\n")

    return ai_ok


def generate_test_deck():
    """Generate a test deck with first 10 words."""
    print("\n" + "=" * 60)
    print("GENERATING TEST DECK (10 words)")
    print("=" * 60 + "\n")

    config.print_config()
    print()

    # Show warnings
    for warning in config.validate_config():
        print(f"WARNING: {warning}")
    print()

    # Load progress
    progress = progress_manager.load_progress()

    # Get first 10 words
    words = frequency_list.get_word_batch(0, 10)

    print(f"Processing {len(words)} test words...\n")

    # Process words
    cards = process_batch(words, progress)

    # Build test deck
    print("\nBuilding test deck...")
    output_path = deck_builder.build_test_deck(cards, "romanian_test_10.apkg")

    print("\n" + "=" * 60)
    print("TEST DECK COMPLETE!")
    print(f"Output: {output_path}")
    print(f"Cards: {len(cards)}")
    print("=" * 60 + "\n")

    # Show statistics
    stats = progress_manager.get_statistics(progress)
    print("Statistics:")
    for key, value in stats.items():
        print(f"  {key}: {value}")


def generate_full_deck(count: int = None):
    """
    Generate the full deck (or specified number of words).

    Args:
        count: Number of words to process (None = all)
    """
    print("\n" + "=" * 60)
    print("GENERATING ROMANIAN FREQUENCY DECK")
    print("=" * 60 + "\n")

    config.print_config()
    print()

    # Show warnings
    for warning in config.validate_config():
        print(f"WARNING: {warning}")
    print()

    # Load progress
    progress = progress_manager.load_progress()

    # Determine how many words to process
    available = frequency_list.get_total_words()
    target = min(count or available, available)

    print(f"Available words: {available}")
    print(f"Target: {target}")
    print(f"Already processed: {progress_manager.get_processed_count(progress)}")
    print()

    # Get words
    words = frequency_list.get_word_batch(0, target)

    # Process
    cards = process_batch(words, progress)

    # Build deck
    print("\nBuilding deck...")
    output_path = deck_builder.build_deck(cards)

    print("\n" + "=" * 60)
    print("DECK GENERATION COMPLETE!")
    print(f"Output: {output_path}")
    print(f"Total cards: {len(cards)}")
    print("=" * 60 + "\n")

    # Show statistics
    stats = progress_manager.get_statistics(progress)
    print("Statistics:")
    for key, value in stats.items():
        print(f"  {key}: {value}")


def main():
    parser = argparse.ArgumentParser(
        description="Generate Romanian vocabulary Anki deck",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__
    )

    parser.add_argument(
        "--test",
        action="store_true",
        help="Generate a test deck with first 10 words"
    )

    parser.add_argument(
        "--count",
        type=int,
        default=None,
        help="Number of words to process"
    )

    parser.add_argument(
        "--clear-progress",
        action="store_true",
        help="Clear saved progress and start fresh"
    )

    parser.add_argument(
        "--check-apis",
        action="store_true",
        help="Test API connections and exit"
    )

    args = parser.parse_args()

    # Clear progress if requested
    if args.clear_progress:
        progress_manager.clear_progress()

    # Check APIs if requested
    if args.check_apis:
        check_api_connections()
        return

    # Generate deck
    if args.test:
        generate_test_deck()
    else:
        generate_full_deck(args.count)


if __name__ == "__main__":
    main()
