#!/usr/bin/env python3
"""Generate an Anki .apkg deck from the flashcard-quality-export JSON contract."""
from __future__ import annotations

import hashlib
import json
import os
import sys
from pathlib import Path
from typing import Optional

import genanki

DATA_FILE = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/tmp/anki_cards_data.json")


CARD_CSS = """
.card {
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Arial, sans-serif;
    font-size: 19px;
    text-align: center;
    color: #1f2937;
    background-color: #fafaf9;
    padding: 24px 20px;
    line-height: 1.65;
}
.card b { color: #be185d; font-weight: 600; }
.card i { color: #4338ca; }
.card .cloze { font-weight: 600; color: #1d4ed8; }
hr#answer {
    border: none;
    border-top: 1px solid #d4d4d8;
    margin: 18px 0;
}
#extra {
    margin-top: 18px;
    padding-top: 14px;
    border-top: 1px solid #e4e4e7;
    font-size: 14px;
    color: #52525b;
    text-align: left;
    line-height: 1.5;
}
.nightMode .card, .night_mode .card {
    color: #e4e4e7;
    background-color: #18181b;
}
.nightMode .card b, .night_mode .card b { color: #f472b6; }
.nightMode .card i, .night_mode .card i { color: #a5b4fc; }
.nightMode .card .cloze, .night_mode .card .cloze { color: #60a5fa; }
.nightMode hr#answer, .night_mode hr#answer { border-top-color: #3f3f46; }
.nightMode #extra, .night_mode #extra {
    color: #a1a1aa;
    border-top-color: #3f3f46;
}
"""


def stable_id(namespace: str, text: str) -> int:
    return int(hashlib.sha1(f"{namespace}:{text}".encode("utf-8")).hexdigest()[:8], 16)


def tags(value: Optional[str]) -> list[str]:
    return value.split() if value else []


def main() -> int:
    data = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    deck_name = data["deck_name"]
    output_path = Path(data["output_path"])

    basic_model = genanki.Model(
        241001001,
        "Flashcard Quality Export - Basic",
        fields=[{"name": "Frente"}, {"name": "Verso"}, {"name": "Extra"}],
        templates=[{
            "name": "Card",
            "qfmt": '<div class="card">{{Frente}}</div>',
            "afmt": '<div class="card">{{FrontSide}}<hr id="answer">{{Verso}}{{#Extra}}<div id="extra">{{Extra}}</div>{{/Extra}}</div>',
        }],
        css=CARD_CSS,
    )
    reversed_model = genanki.Model(
        241001002,
        "Flashcard Quality Export - Reversed",
        fields=[{"name": "Frente"}, {"name": "Verso"}, {"name": "Extra"}],
        templates=[
            {
                "name": "Normal",
                "qfmt": '<div class="card">{{Frente}}</div>',
                "afmt": '<div class="card">{{FrontSide}}<hr id="answer">{{Verso}}{{#Extra}}<div id="extra">{{Extra}}</div>{{/Extra}}</div>',
            },
            {
                "name": "Reverse",
                "qfmt": '<div class="card">{{Verso}}</div>',
                "afmt": '<div class="card">{{FrontSide}}<hr id="answer">{{Frente}}{{#Extra}}<div id="extra">{{Extra}}</div>{{/Extra}}</div>',
            },
        ],
        css=CARD_CSS,
    )
    cloze_model = genanki.Model(
        241001003,
        "Flashcard Quality Export - Cloze",
        fields=[{"name": "Texto"}, {"name": "Extra"}],
        templates=[{
            "name": "Cloze",
            "qfmt": '<div class="card">{{cloze:Texto}}</div>',
            "afmt": '<div class="card">{{cloze:Texto}}{{#Extra}}<div id="extra">{{Extra}}</div>{{/Extra}}</div>',
        }],
        css=CARD_CSS,
        model_type=genanki.Model.CLOZE,
    )

    deck = genanki.Deck(stable_id("deck", deck_name), deck_name)

    for card in data.get("basic", []) or []:
        deck.add_note(genanki.Note(
            model=basic_model,
            fields=[card["front"], card["back"], card.get("extra", "")],
            guid=str(stable_id("basic", card["front"])),
            tags=tags(card.get("tags")),
        ))
    for card in data.get("reversed", []) or []:
        deck.add_note(genanki.Note(
            model=reversed_model,
            fields=[card["front"], card["back"], card.get("extra", "")],
            guid=str(stable_id("reversed", f"{card['front']}|{card['back']}")),
            tags=tags(card.get("tags")),
        ))
    for card in data.get("cloze", []) or []:
        deck.add_note(genanki.Note(
            model=cloze_model,
            fields=[card["text"], card.get("extra", "")],
            guid=str(stable_id("cloze", card["text"])),
            tags=tags(card.get("tags")),
        ))

    os.makedirs(output_path.parent, exist_ok=True)
    genanki.Package(deck).write_to_file(str(output_path))
    total = len(data.get("basic", []) or []) + len(data.get("reversed", []) or []) + len(data.get("cloze", []) or [])
    print(f"Arquivo gerado: {output_path}")
    print(f"Total: {total} notas ({len(data.get('cloze', []) or [])} cloze, {len(data.get('basic', []) or [])} basic, {len(data.get('reversed', []) or [])} reversed)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
