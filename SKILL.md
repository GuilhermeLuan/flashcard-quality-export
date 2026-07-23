---
name: flashcard-quality-export
description: Flashcard deck creation and Anki export from pasted content, notes, PDFs, cadernos de erros, or study material. Use when the user wants high-quality flashcards, Anki `.apkg` output, card-quality review, PT-BR proofreading, omission audits, or asks for `$cards`-style deck generation from source content.
---

# Flashcard Quality Export

Create source-grounded Anki decks whose cards are narrow retrieval tasks, then validate and export them. Treat the `.apkg` artifact as the deliverable unless the user explicitly asks for draft-only cards.

## Workflow

1. Load the quality rubric in `references/card-quality.md` before drafting or reviewing cards. Complete when the atomicity, retrieval, evidence, PT-BR, and export rules are visible in context.

2. Inspect the source and decide the deck scope. Extract only learnable, source-supported knowledge; mark each candidate as `keep`, `omit`, or `unsure`. Preserve user-supplied examples, mnemonics, exam traps, mistake triggers, and worked steps. Complete when every important source segment is either represented by a candidate card or named in an omission log.

3. Draft cards as retrieval tasks:
   - Use `basic` cards for direct recall.
   - Use `cloze` cards for exact terms, contrasts, formulas, and context-rich fill-in prompts.
   - Use `reversed` cards only for genuinely bidirectional associations.
   - Split multi-facet definitions, long answers, lists, and processes into multiple cards.
   - Add `extra` for examples, caveats, mnemonics, or why a trap matters; keep the graded answer short.
   - Write every `front`, `back`, `text`, and `extra` as self-contained study content. Never mention its origin with phrases such as "nas notas", "na fonte", "no material" or equivalent; state the rule, context, or example directly.
   Complete when each card asks for one idea and has enough context to be answerable without rereading the source.

4. Review the deck before export. Apply the manual checklist in `references/card-quality.md`, then run:

```bash
python3 /Users/guilherme/.codex/skills/flashcard-quality-export/scripts/quality_gate.py /tmp/anki_cards_data.json
```

Fix every error and consciously accept or fix every warning. Do a PT-BR proofreading pass for accents, agreement, punctuation, technical terms, and rough-note phrasing. Complete when the validator passes and no known spelling issue remains.

5. Export the `.apkg`. Prefer an existing project generator when the workspace has one and its config matches the request; otherwise run the bundled exporter with an interpreter that has `genanki`:

```bash
python3 /Users/guilherme/.codex/skills/flashcard-quality-export/scripts/gen_anki_deck.py /tmp/anki_cards_data.json
```

If `genanki` is missing, use an existing temp runtime first; otherwise create an isolated temp venv instead of installing into the system interpreter. Complete when the command prints the output path.

6. Validate the artifact. Run `unzip -t <deck.apkg>` and, when possible, inspect `collection.anki2` note counts with `sqlite3`. Complete only when the package is readable and the count matches the exported cards.

## JSON Contract

Use this deck shape for validators and exporters:

```json
{
  "deck_name": "Readable Deck Name",
  "output_path": "/absolute/path/deck-name.apkg",
  "basic": [{"front": "...", "back": "...", "extra": "...", "tags": "topic::subtopic"}],
  "reversed": [{"front": "...", "back": "...", "extra": "...", "tags": "topic::subtopic"}],
  "cloze": [{"text": "... {{c1::answer::hint}} ...", "extra": "...", "tags": "topic::subtopic"}]
}
```

Keep tags ASCII and Anki-safe. Use absolute `output_path`. Avoid overwriting an existing deck unless the user asked for replacement.

## Reporting

Final response must name the `.apkg` path, card count by type, validation performed, and any intentional omissions. If export was blocked, report the blocker and leave the reviewed JSON path so export can resume.
