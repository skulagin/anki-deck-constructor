import genanki
import random
import tempfile
import os


def _extract_fields(template: dict) -> list[str]:
    seen = []
    for block in template.get("front", []) + template.get("back", []):
        field = block.get("field")
        if field and field not in seen:
            seen.append(field)
    return seen


def build_apkg(template: dict, words: list[dict]) -> str:
    fields = _extract_fields(template)
    if not fields:
        fields = ["Word"]

    model = genanki.Model(
        random.randrange(1 << 30, 1 << 31),
        template.get("name", "CardCraft Deck"),
        fields=[{"name": f} for f in fields],
        templates=[
            {
                "name": "Card 1",
                "qfmt": template.get("_front_html", "{{" + fields[0] + "}}"),
                "afmt": template.get("_back_html", "{{FrontSide}}<hr>{{" + (fields[1] if len(fields) > 1 else fields[0]) + "}}"),
            }
        ],
        css=template.get("_css", ""),
    )

    deck = genanki.Deck(
        random.randrange(1 << 30, 1 << 31),
        template.get("name", "CardCraft Deck"),
    )

    for word in words:
        field_values = [word.get(f, "") for f in fields]
        note = genanki.Note(model=model, fields=field_values)
        deck.add_note(note)

    tmp_path = tempfile.mktemp(suffix=".apkg")
    genanki.Package(deck).write_to_file(tmp_path)
    return tmp_path
