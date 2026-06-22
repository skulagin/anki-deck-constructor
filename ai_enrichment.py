"""
AI-powered content enrichment for Romanian vocabulary cards.
Uses OpenRouter API for access to multiple AI models.
"""
import json
import time
import re
from typing import Optional
import requests
import config

# Rate limiting state
_last_request_time = 0


def _rate_limit():
    """Apply rate limiting between API requests."""
    global _last_request_time
    elapsed = time.time() - _last_request_time
    if elapsed < config.AI_REQUEST_DELAY:
        time.sleep(config.AI_REQUEST_DELAY - elapsed)
    _last_request_time = time.time()


ENRICHMENT_PROMPT = """You are a Romanian language expert. Generate detailed learning data for the following Romanian word/phrase.

Word: {word_ro}
Basic translation: {basic_translation}
Part of speech: {part_of_speech}

Return ONLY a valid JSON object with these exact fields:
{{
    "word_en": "precise English translation (multiple meanings separated by /)",
    "grammar": "grammatical information - for verbs: present tense conjugation (eu/tu/el/noi/voi/ei), past participle; for nouns: singular/plural with definite articles (e.g., masă/masa/mese/mesele); for adjectives: m/f/pl forms",
    "examples_ro": ["2-3 natural example sentences in Romanian"],
    "examples_en": ["corresponding English translations"],
    "notes": "usage notes, register, or common mistakes (optional, can be empty string)",
    "image_query": "short English search query (2-4 words) to find a relevant image - be specific and visual (e.g., for 'masă' use 'wooden dining table furniture', for 'a merge' use 'person walking street', for 'frumos' use 'beautiful sunset landscape')"
}}

Requirements:
- Return ONLY the JSON object, no markdown, no explanation
- All strings must be properly escaped
- Examples should be practical, everyday sentences
- Grammar field should be formatted for easy reading
- image_query must be descriptive and visual, optimized for image search"""


def extract_json_from_response(text: str) -> Optional[dict]:
    """
    Extract JSON from API response, handling various formats.

    Args:
        text: Raw response text

    Returns:
        Parsed JSON dict or None
    """
    text = text.strip()

    # Try to find JSON in code blocks
    code_block_pattern = r'```(?:json)?\s*([\s\S]*?)\s*```'
    match = re.search(code_block_pattern, text)
    if match:
        text = match.group(1)

    # Try to find JSON object directly
    json_pattern = r'\{[\s\S]*\}'
    match = re.search(json_pattern, text)
    if match:
        text = match.group(0)

    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return None


def enrich_with_openrouter(word_ro: str, basic_translation: str, part_of_speech: str) -> Optional[dict]:
    """
    Enrich word data using OpenRouter API.

    Args:
        word_ro: Romanian word
        basic_translation: Basic English translation
        part_of_speech: Part of speech (verb, noun, etc.)

    Returns:
        Enriched data dict or None on failure
    """
    if not config.OPENROUTER_API_KEY:
        return None

    _rate_limit()

    prompt = ENRICHMENT_PROMPT.format(
        word_ro=word_ro,
        basic_translation=basic_translation,
        part_of_speech=part_of_speech
    )

    headers = {
        "Authorization": f"Bearer {config.OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://github.com/romanian-anki-deck",
        "X-Title": "Romanian Anki Deck Generator"
    }

    payload = {
        "model": config.MODEL_NAME,
        "messages": [
            {
                "role": "user",
                "content": prompt
            }
        ],
        "temperature": 0.3,
        "max_tokens": 1024
    }

    try:
        response = requests.post(
            f"{config.OPENROUTER_BASE_URL}/chat/completions",
            headers=headers,
            json=payload,
            timeout=30
        )
        response.raise_for_status()

        data = response.json()
        response_text = data["choices"][0]["message"]["content"]

        result = extract_json_from_response(response_text)

        if result:
            # Ensure required fields exist
            result.setdefault("word_en", basic_translation)
            result.setdefault("grammar", f"[{part_of_speech}]")
            result.setdefault("examples_ro", [])
            result.setdefault("examples_en", [])
            result.setdefault("notes", "")
            result.setdefault("image_query", basic_translation)

            # Add original word
            result["word_ro"] = word_ro

            return result
        else:
            print(f"    [Warning] Could not parse JSON for '{word_ro}'")
            return None

    except requests.exceptions.RequestException as e:
        print(f"    [Error] OpenRouter API request failed for '{word_ro}': {e}")
        return None
    except (KeyError, IndexError) as e:
        print(f"    [Error] Unexpected API response format for '{word_ro}': {e}")
        return None


def create_fallback_data(word_ro: str, basic_translation: str, part_of_speech: str) -> dict:
    """
    Create basic fallback data when AI enrichment is not available.

    Args:
        word_ro: Romanian word
        basic_translation: Basic English translation
        part_of_speech: Part of speech

    Returns:
        Basic card data dict
    """
    grammar_templates = {
        "verb": "[verb] - conjugate based on standard Romanian patterns",
        "noun": "[noun] - check gender and article",
        "adjective": "[adjective] - agrees with noun in gender/number",
        "pronoun": "[pronoun]",
        "adverb": "[adverb]",
        "preposition": "[preposition]",
        "conjunction": "[conjunction]",
        "phrase": "[phrase/expression]",
        "number": "[numeral]"
    }

    # Generate simple image query from translation
    image_query = basic_translation.replace("to ", "").split("/")[0].strip()

    return {
        "word_ro": word_ro,
        "word_en": basic_translation,
        "grammar": grammar_templates.get(part_of_speech, f"[{part_of_speech}]"),
        "examples_ro": [f"Exemplu: {word_ro}."],
        "examples_en": [f"Example: {basic_translation}."],
        "notes": "",
        "image_query": image_query
    }


def enrich_word(word_ro: str, basic_translation: str, part_of_speech: str) -> dict:
    """
    Enrich word data using AI or fallback to basic data.

    Args:
        word_ro: Romanian word
        basic_translation: Basic English translation
        part_of_speech: Part of speech

    Returns:
        Complete card data dict
    """
    enriched = enrich_with_openrouter(word_ro, basic_translation, part_of_speech)

    if enriched is None:
        enriched = create_fallback_data(word_ro, basic_translation, part_of_speech)

    return enriched


def batch_enrich(words: list, delay: float = None) -> list:
    """
    Enrich a batch of words.

    Args:
        words: List of tuples (word_ro, basic_translation, part_of_speech)
        delay: Override delay between requests (uses config if None)

    Returns:
        List of enriched word dictionaries
    """
    results = []

    for i, (word_ro, basic_translation, part_of_speech) in enumerate(words):
        print(f"  Enriching {i+1}/{len(words)}: {word_ro}")
        enriched = enrich_word(word_ro, basic_translation, part_of_speech)
        results.append(enriched)

    return results


def test_api_connection() -> bool:
    """
    Test OpenRouter API connection.

    Returns:
        True if API is working, False otherwise
    """
    if not config.OPENROUTER_API_KEY:
        print("OpenRouter API key not configured")
        return False

    try:
        headers = {
            "Authorization": f"Bearer {config.OPENROUTER_API_KEY}",
            "Content-Type": "application/json"
        }

        payload = {
            "model": config.MODEL_NAME,
            "messages": [{"role": "user", "content": "Say 'OK' if you can read this."}],
            "max_tokens": 10
        }

        response = requests.post(
            f"{config.OPENROUTER_BASE_URL}/chat/completions",
            headers=headers,
            json=payload,
            timeout=15
        )
        response.raise_for_status()

        print(f"OpenRouter API connection successful (model: {config.MODEL_NAME})")
        return True

    except Exception as e:
        print(f"OpenRouter API connection failed: {e}")
        return False
