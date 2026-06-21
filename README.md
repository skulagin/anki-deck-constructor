# CardCraft

A browser-based Anki deck constructor with a visual card editor. Design card templates visually, enter word lists, and export ready-to-import `.apkg` files.

## Quick Start

```bash
docker compose up
```

Then open http://localhost:3000.

## Development

**Frontend** (Next.js 14):
```bash
cd frontend
npm install
npm run dev   # http://localhost:3000
```

**Backend** (FastAPI):
```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload   # http://localhost:8000
```

Set `NEXT_PUBLIC_API_URL=http://localhost:8000` (default) if running without Docker.

## How It Works

1. **Design** — pick a template preset or build your own by adding/removing blocks (Word, Translation, Type-in Input, Grammar, Examples, Image, Audio, etc.)
2. **Preview** — see the card live in desktop or mobile frame, light or dark mode; click "Flip Card" to see front/back
3. **Input** — enter words in the bottom textarea, one per line, comma-separated columns matching your template fields
4. **Export** — click "Export .apkg" to download the Anki package; import it into Anki desktop or AnkiDroid

## Integrating Your Existing Scripts

If you have AI enrichment, TTS audio, or image-fetching scripts, wire them into:

- `backend/services/enrichment.py` — AI grammar/examples enrichment
- `backend/services/audio.py` — TTS audio generation
- `backend/services/images.py` — image search/fetch

The WebSocket generation pipeline (`/ws/generate`) will call these per-word in Phase 3.

## Phases

| Phase | Status | Scope |
|---|---|---|
| 1 — Skeleton | Done | Static 3-panel layout, manual word input, `.apkg` export |
| 2 — Visual Editor | Planned | Drag-and-drop blocks, Framer Motion flip animation |
| 3 — AI Pipeline | Planned | WebSocket streaming, AI enrichment, TTS audio, images |
| 4 — Polish | Planned | CSV import, template library, AnkiConnect |
