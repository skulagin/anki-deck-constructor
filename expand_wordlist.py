#!/usr/bin/env python3
"""
Expand the Romanian frequency word list using AI.
Generates batches of words and appends them to frequency_list.py
"""
import json
import re
import time
import requests
import config

BATCH_SIZE = 50  # Words per AI request

PROMPT_TEMPLATE = """Generate exactly {count} Romanian frequency words for language learners.

Current word count: {current_count}
Target frequency rank: {start} to {end}

Focus on these categories for a balanced vocabulary:
- Common verbs (daily actions, emotions, communication)
- Everyday nouns (objects, places, concepts, body parts, clothing)
- Useful adjectives (descriptions, qualities, states)
- Important adverbs (time, manner, frequency)
- Common phrases and expressions

IMPORTANT RULES:
1. Words should be appropriate for frequency rank {start}-{end}
2. DO NOT include any of these already existing words: {sample_existing}
3. Include a mix of word types
4. Focus on practical, everyday vocabulary
5. Include some useful phrases/expressions

Return ONLY a valid JSON array with exactly {count} items:
[
  ["romanian_word", "english_translation", "part_of_speech"],
  ["romanian_word", "english_translation", "part_of_speech"]
]

part_of_speech must be one of: verb, noun, adjective, adverb, pronoun, preposition, conjunction, phrase, number

NO markdown, NO explanation, ONLY the JSON array."""


def load_existing_words() -> list:
    """Load existing words from frequency_list.py by parsing the file."""
    words = []
    try:
        with open("frequency_list.py", "r", encoding="utf-8") as f:
            content = f.read()

        # Find all tuples in FREQUENCY_WORDS
        pattern = r'\("([^"]+)",\s*"([^"]+)",\s*"([^"]+)"\)'
        matches = re.findall(pattern, content)
        words = [m[0] for m in matches]
    except Exception as e:
        print(f"Error loading existing words: {e}")
    return words


def generate_words_batch(start: int, count: int, existing: list) -> list:
    """Generate a batch of words using AI."""
    if not config.OPENROUTER_API_KEY:
        print("Error: OPENROUTER_API_KEY not set")
        return []

    # Sample of existing words to avoid duplicates - include more words for better filtering
    sample_size = min(300, len(existing))
    sample = existing[-sample_size:] if existing else []

    prompt = PROMPT_TEMPLATE.format(
        count=count,
        current_count=len(existing),
        start=start,
        end=start + count - 1,
        sample_existing=", ".join(sample[:150])  # Show 150 recent words
    )

    headers = {
        "Authorization": f"Bearer {config.OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
    }

    payload = {
        "model": config.MODEL_NAME,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.7,
        "max_tokens": 4096
    }

    try:
        response = requests.post(
            f"{config.OPENROUTER_BASE_URL}/chat/completions",
            headers=headers,
            json=payload,
            timeout=60
        )
        response.raise_for_status()

        text = response.json()["choices"][0]["message"]["content"]

        # Extract JSON array
        text = text.strip()
        if text.startswith("```"):
            text = re.sub(r'^```\w*\n?', '', text)
            text = re.sub(r'\n?```$', '', text)

        # Find JSON array
        match = re.search(r'\[[\s\S]*\]', text)
        if match:
            text = match.group(0)

        words = json.loads(text)

        # Validate and filter
        valid_pos = {"verb", "noun", "adjective", "adverb", "pronoun",
                     "preposition", "conjunction", "phrase", "number"}
        result = []
        existing_set = set(existing)

        for item in words:
            if (isinstance(item, list) and
                len(item) == 3 and
                item[2] in valid_pos and
                item[0] not in existing_set and
                item[0] not in [r[0] for r in result]):
                result.append(tuple(item))
                existing_set.add(item[0])

        return result

    except json.JSONDecodeError as e:
        print(f"JSON parse error: {e}")
        print(f"Response text: {text[:500]}...")
        return []
    except Exception as e:
        print(f"Error generating words: {e}")
        return []


def append_words_to_file(new_words: list):
    """Append new words to frequency_list.py properly."""
    with open("frequency_list.py", "r", encoding="utf-8") as f:
        content = f.read()

    # Find FREQUENCY_WORDS list closing bracket - it's a ] on its own line
    # Pattern: last tuple entry, then ] on its own line before def or EOF
    pattern = r'(\("[^"]+",\s*"[^"]+",\s*"[^"]+"\),?\s*\n)(\]\s*\n)'
    match = re.search(pattern, content)

    if not match:
        print("Error: Could not find FREQUENCY_WORDS closing bracket")
        return False

    # Format new words
    new_entries = []
    for w in new_words:
        # Escape any quotes in the strings
        word_ro = w[0].replace('"', '\\"')
        word_en = w[1].replace('"', '\\"')
        pos = w[2]
        new_entries.append(f'    ("{word_ro}", "{word_en}", "{pos}")')

    new_text = ",\n".join(new_entries)

    # Find insert position - right before the closing ]
    insert_pos = match.start(2)
    before_bracket = content[:insert_pos].rstrip()

    # Ensure the last entry has a comma
    if before_bracket.endswith(","):
        new_content = before_bracket + "\n" + new_text + ",\n" + content[insert_pos:]
    else:
        new_content = before_bracket + ",\n" + new_text + ",\n" + content[insert_pos:]

    with open("frequency_list.py", "w", encoding="utf-8") as f:
        f.write(new_content)

    return True


def main():
    import argparse
    parser = argparse.ArgumentParser(description="Expand Romanian word list using AI")
    parser.add_argument("--count", type=int, default=50, help="Words per batch (default: 50)")
    parser.add_argument("--batches", type=int, default=1, help="Number of batches (default: 1)")
    parser.add_argument("--delay", type=float, default=2.0, help="Delay between batches in seconds")
    args = parser.parse_args()

    existing = load_existing_words()
    print(f"Current word count: {len(existing)}")

    total_added = 0

    for batch in range(args.batches):
        start = len(existing) + 1
        print(f"\n[Batch {batch+1}/{args.batches}] Generating words {start}-{start+args.count-1}...")

        new_words = generate_words_batch(start, args.count, existing)

        if new_words:
            print(f"  Generated {len(new_words)} new words")
            if append_words_to_file(new_words):
                total_added += len(new_words)
                existing.extend([w[0] for w in new_words])
                print(f"  Added to file. Total now: {len(existing)}")
            else:
                print("  Failed to append to file")
        else:
            print("  No words generated")

        if batch < args.batches - 1:
            print(f"  Waiting {args.delay}s before next batch...")
            time.sleep(args.delay)

    print(f"\n{'='*50}")
    print(f"Total words added: {total_added}")
    print(f"New total word count: {len(existing)}")
    print(f"{'='*50}")


if __name__ == "__main__":
    main()
