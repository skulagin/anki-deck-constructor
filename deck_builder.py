"""
Anki deck builder using genanki library.
Creates the .apkg file with all cards, media, and subdecks.
"""
import genanki
from pathlib import Path
from typing import List, Optional
import config
import card_template


def create_model() -> genanki.Model:
    """
    Create the Anki note model (card type) with all fields and templates.

    Returns:
        genanki.Model instance
    """
    return genanki.Model(
        config.MODEL_ID,
        'Romanian Vocabulary',
        fields=card_template.FIELDS,
        templates=[
            {
                'name': 'Romanian Card',
                'qfmt': card_template.FRONT_TEMPLATE,
                'afmt': card_template.BACK_TEMPLATE,
            },
        ],
        css=card_template.CARD_CSS
    )


def create_subdecks(base_name: str = None) -> dict:
    """
    Create subdeck structures for organizing words by frequency.

    Args:
        base_name: Base name for the deck hierarchy (uses config.DECK_NAME if None)

    Returns:
        Dictionary mapping frequency range to deck instance
    """
    if base_name is None:
        base_name = config.DECK_NAME

    subdecks = {}

    for i in range(0, config.TOTAL_WORDS, config.WORDS_PER_SUBDECK):
        start = i + 1
        end = min(i + config.WORDS_PER_SUBDECK, config.TOTAL_WORDS)
        range_name = f"{start}-{end}"
        deck_name = f"{base_name}::{range_name}"

        # Generate unique deck ID based on range
        deck_id = config.DECK_ID_BASE + i

        subdecks[range_name] = genanki.Deck(deck_id, deck_name)

    return subdecks


def get_subdeck_for_index(subdecks: dict, index: int) -> genanki.Deck:
    """
    Get the appropriate subdeck for a word at a given frequency index.

    Args:
        subdecks: Dictionary of subdecks
        index: 0-based index of the word in frequency list

    Returns:
        The appropriate subdeck for this word
    """
    # Calculate which range this index belongs to
    range_start = (index // config.WORDS_PER_SUBDECK) * config.WORDS_PER_SUBDECK + 1
    range_end = min(range_start + config.WORDS_PER_SUBDECK - 1, config.TOTAL_WORDS)
    range_name = f"{range_start}-{range_end}"

    return subdecks.get(range_name)


def create_note(model: genanki.Model, card_data: dict) -> genanki.Note:
    """
    Create an Anki note from card data.

    Args:
        model: The note model to use
        card_data: Dictionary with card fields

    Returns:
        genanki.Note instance
    """
    # Format examples (join multiple examples if present)
    examples_ro = card_data.get("examples_ro", [])
    examples_en = card_data.get("examples_en", [])

    if isinstance(examples_ro, list):
        examples_ro_str = "<br>".join(f"• {ex}" for ex in examples_ro)
    else:
        examples_ro_str = examples_ro

    if isinstance(examples_en, list):
        examples_en_str = "<br>".join(f"• {ex}" for ex in examples_en)
    else:
        examples_en_str = examples_en

    # Get audio and image tags
    audio_file = card_data.get("audio_file")
    audio_tag = f"[sound:{audio_file}]" if audio_file else ""

    image_file = card_data.get("image_file")
    image_tag = f'<img src="{image_file}">' if image_file else ""

    # Create the note with all fields
    note = genanki.Note(
        model=model,
        fields=[
            card_data.get("word_ro", ""),
            card_data.get("word_en", ""),
            card_data.get("grammar", ""),
            examples_ro_str,
            examples_en_str,
            image_tag,
            audio_tag,
            card_data.get("notes", ""),
        ]
    )

    return note


def collect_media_files(cards: List[dict]) -> List[str]:
    """
    Collect all media file paths for packaging.

    Args:
        cards: List of card data dictionaries

    Returns:
        List of absolute file paths for media
    """
    media_files = []

    for card in cards:
        # Audio files
        audio_file = card.get("audio_file")
        if audio_file:
            audio_path = config.AUDIO_DIR / audio_file
            if audio_path.exists():
                media_files.append(str(audio_path))

        # Image files
        image_file = card.get("image_file")
        if image_file:
            image_path = config.IMAGES_DIR / image_file
            if image_path.exists():
                media_files.append(str(image_path))

    return media_files


def build_deck(cards: List[dict], output_path: Optional[Path] = None) -> Path:
    """
    Build the complete Anki deck package.

    Args:
        cards: List of card data dictionaries
        output_path: Optional custom output path

    Returns:
        Path to the generated .apkg file
    """
    if output_path is None:
        output_path = config.DECK_OUTPUT

    print(f"Building deck with {len(cards)} cards...")

    # Create model and subdecks
    model = create_model()
    subdecks = create_subdecks()

    # Add cards to appropriate subdecks
    for idx, card_data in enumerate(cards):
        subdeck = get_subdeck_for_index(subdecks, idx)
        if subdeck:
            note = create_note(model, card_data)
            subdeck.add_note(note)

    # Collect all decks that have cards
    decks_with_cards = [deck for deck in subdecks.values() if len(deck.notes) > 0]

    if not decks_with_cards:
        print("No cards to add to deck!")
        return output_path

    # Collect media files
    media_files = collect_media_files(cards)
    print(f"Including {len(media_files)} media files...")

    # Create package with all decks
    package = genanki.Package(decks_with_cards)
    package.media_files = media_files

    # Write the package
    package.write_to_file(str(output_path))
    print(f"Deck saved to: {output_path}")

    return output_path


def build_test_deck(cards: List[dict], output_name: str = "test_deck.apkg") -> Path:
    """
    Build a small test deck for verification.

    Args:
        cards: List of card data (limited set)
        output_name: Name of test output file

    Returns:
        Path to test deck
    """
    output_path = config.OUTPUT_DIR / output_name
    return build_deck(cards, output_path)
