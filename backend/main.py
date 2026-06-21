import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.background import BackgroundTasks
from pydantic import BaseModel

from services.export import build_apkg

app = FastAPI(title="CardCraft API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ExportPayload(BaseModel):
    template: dict
    words: list[dict]


@app.get("/api/health")
async def health():
    return {"status": "ok"}


@app.post("/api/export")
async def export_deck(payload: ExportPayload, background_tasks: BackgroundTasks):
    path = build_apkg(payload.template, payload.words)
    deck_name = payload.template.get("name", "deck")
    filename = f"{deck_name.lower().replace(' ', '_')}.apkg"
    background_tasks.add_task(os.unlink, path)
    return FileResponse(
        path,
        filename=filename,
        media_type="application/octet-stream",
    )
