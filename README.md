# Romanian Anki Deck Generator

Automated Anki flashcard deck generator for learning Romanian, powered by AI enrichment and smart image search.

## Features

- **500+ frequency words** (expandable to 5000+) — organized into subdecks
- **AI enrichment** — grammar, usage examples via OpenRouter API
- **Smart image search** — AI generates optimal search queries for each word
- **Audio pronunciation** — automatic TTS generation via Google TTS
- **Size optimization** — images compressed to 500px max
- **Progress saving** — resumes from where it stopped on restart
- **Expandable word list** — add more words via AI script

## How Smart Image Search Works

Instead of searching by simple translation, AI generates an optimized `Image_Query` field:

| Word | Simple Translation | AI Image Query |
|------|-------------------|----------------|
| masă | table | wooden dining table furniture |
| a merge | to go | person walking street |
| frumos | beautiful | beautiful sunset landscape |
| apă | water | glass of water drinking |

This significantly improves image relevance.

## Card Structure

| Field | Description |
|-------|-------------|
| Word_RO | Romanian word |
| Word_EN | English translation |
| Grammar | Conjugations, forms, articles |
| Examples_RO | Example sentences in Romanian |
| Examples_EN | Translated examples |
| Image | AI-selected illustration |
| Audio | Pronunciation |

## Quick Start

### 1. Setup Environment

```bash
cd anki-script

# Create virtual environment
python3 -m venv venv

# Activate
source venv/bin/activate  # Linux/macOS
venv\Scripts\activate     # Windows

# Install dependencies
pip install -r requirements.txt
```

### 2. Get OpenRouter API Key

1. Register at [openrouter.ai](https://openrouter.ai/)
2. Go to [Keys](https://openrouter.ai/keys)
3. Create a new API key
4. Add credits (~$0.10 per 1M tokens for Gemini Flash)

> **Note:** No API keys needed for images and audio — uses free DuckDuckGo Images and Google TTS.

### 3. Configure

```bash
cp .env.example .env
nano .env  # or any editor
```

Minimal configuration:

```env
OPENROUTER_API_KEY=sk-or-v1-xxxxxxxxxx
```

Full configuration:

```env
OPENROUTER_API_KEY=sk-or-v1-xxxxxxxxxx
MODEL_NAME=google/gemini-2.0-flash-001
DECK_NAME=Romanian Frequency
TOTAL_WORDS=5000
WORDS_PER_SUBDECK=1000
BATCH_SIZE=10
AI_REQUEST_DELAY=0.5
IMAGE_REQUEST_DELAY=0.3
MAX_IMAGE_SIZE=500
SKIP_IMAGES=false
SKIP_AUDIO=false
```

### 4. Generate Deck

```bash
# Test API connection
python generate_deck.py --check-apis

# Test deck (10 words)
python generate_deck.py --test

# Generate 500 words
python generate_deck.py --count 500

# Generate all words in list
python generate_deck.py
```

## Expanding Word List

Current list contains 500 words. To add more via AI:

```bash
# Add 100 words
python expand_wordlist.py --count 100

# Add 500 words (5 batches of 100)
python expand_wordlist.py --count 100 --batches 5
```

Or manually edit `frequency_list.py`:

```python
FREQUENCY_WORDS = [
    ("romanian_word", "english_translation", "part_of_speech"),
    # part_of_speech: verb, noun, adjective, adverb, pronoun,
    #                 preposition, conjunction, phrase, number
]
```

## Command Line Options

| Option | Description |
|--------|-------------|
| `--test` | Generate test deck (10 words) |
| `--count N` | Generate N words |
| `--clear-progress` | Clear progress and start fresh |
| `--check-apis` | Test API connection |

## Progress & Resume

Progress is saved to `output/progress.json`. On restart:
- Processed words are skipped
- No duplicate API calls
- Safe to stop (Ctrl+C) and continue

For long-running generation:

```bash
# Background with log
nohup python generate_deck.py --count 500 > generation.log 2>&1 &
tail -f generation.log

# Or use screen/tmux
screen -S anki
python generate_deck.py --count 500
# Ctrl+A, D — detach
# screen -r anki — reattach
```

## Import to Anki

1. Open Anki
2. **File** → **Import**
3. Select `output/romanian_frequency.apkg`
4. Click **Import**

Deck structure:
```
Romanian Frequency
├── 1-1000
├── 1001-2000
├── 2001-3000
├── 3001-4000
└── 4001-5000
```

## Project Structure

```
anki-script/
├── generate_deck.py      # Main generation script
├── expand_wordlist.py    # Expand word list via AI
├── config.py             # Configuration from .env
├── frequency_list.py     # Word list (500+)
├── ai_enrichment.py      # OpenRouter API + Image_Query
├── audio_generator.py    # Google TTS
├── image_fetcher.py      # DuckDuckGo Images + resize
├── card_template.py      # HTML/CSS template
├── deck_builder.py       # Build .apkg via genanki
├── progress_manager.py   # Progress persistence
├── requirements.txt      # Python dependencies
├── .env.example          # Example configuration
└── output/
    ├── audio/            # MP3 files
    ├── images/           # Optimized images
    ├── progress.json     # Generation progress
    └── *.apkg            # Generated decks
```

## Available AI Models

| Model | Cost | Quality | Speed |
|-------|------|---------|-------|
| `google/gemini-2.0-flash-001` | ~$0.10/1M | Good | Fast |
| `anthropic/claude-3.5-sonnet` | ~$3/1M | Excellent | Medium |
| `openai/gpt-4o-mini` | ~$0.15/1M | Good | Fast |

## Technical Details

### Image Search Pipeline

1. AI generates `Image_Query` — optimized search query
2. DuckDuckGo Images searches by query
3. Tries up to 3 URLs on failure
4. Resizes to 500px max, converts to JPEG 85%
5. Falls back to English translation if AI query fails

### Deck Size

- Images: 20-50 KB each
- Audio: 5-10 KB each
- ~500 words: ~50 MB
- ~5000 words: ~500 MB

## Troubleshooting

### "OPENROUTER_API_KEY not set"
- Check `.env` file exists
- Key without quotes: `OPENROUTER_API_KEY=sk-or-v1-xxx`
- Is venv activated?

### Script stopped
- Just restart — it continues from last position
- Check `output/progress.json` for status

### Image search errors
- DuckDuckGo sometimes blocks — wait and retry
- Skip images: `SKIP_IMAGES=true` in `.env`

### Slow generation
- Use Gemini Flash (fastest model)
- Add `SKIP_IMAGES=true` for speed

## Dependencies

- `genanki` — Anki deck generation
- `gtts` — Google Text-to-Speech
- `requests` — HTTP client
- `python-dotenv` — Environment configuration
- `ddgs` — DuckDuckGo search
- `Pillow` — Image processing

## License

MIT License
