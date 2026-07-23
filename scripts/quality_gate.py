#!/usr/bin/env python3
"""Quality gate for flashcard JSON before Anki export."""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

CLOZE_RE = re.compile(r"\{\{c([1-9]\d*)::([^{}]+?)(?:::[^{}]+?)?\}\}")
HTML_TAG_RE = re.compile(r"<[^>]+>")
TAG_RE = re.compile(r"^[A-Za-z0-9_-]+(?:::[A-Za-z0-9_-]+){0,3}$")
BULLET_RE = re.compile(r"(^|\n)\s*(?:[-*]|\d+[.)])\s+")
AMBIGUOUS_RE = re.compile(r"\b(isso|isto|esse processo|essa tecnica|essa técnica|tal conceito|ele|ela|eles|elas)\b", re.I)
ROUGH_PT_RE = re.compile(r"\b(voce|vc|nao|ta|tecnica|politica|economico|consequencia|situacao|definicao)\b", re.I)
SOURCE_LABEL_RE = re.compile(
    r"\b(?:nas?|dessas?|pelas?)\s+(?:notas|anotações|anotacoes|apontamentos)\b"
    r"|\b(?:no|neste|deste|do)\s+material\s+de\s+estudo\b"
    r"|\b(?:na|nesta|desta|da)\s+fonte\b"
    r"|\b(?:segundo|conforme|de\s+acordo\s+com)\s+(?:as?\s+)?(?:notas|anotações|anotacoes|a\s+fonte|o\s+material)\b"
    r"|\b(?:a\s+)?fonte\s+(?:diz|afirma|informa|apresenta)\b",
    re.I,
)
COMPOUND_PROMPT_RE = re.compile(r"\b(o que|qual|quais|quando|onde|quem|como|por que)\b.*\b(e|ou)\b.*\b(o que|qual|quais|quando|onde|quem|como|por que)\b", re.I)
COMPOUND_BACK_RE = re.compile(r"[,;]\s+\S+|\b(e|ou|alem de|além de)\b", re.I)
MATHISH_RE = re.compile(r"(?<![\\{])\b[A-Za-z]\([A-Za-z]\)|\b[A-Za-z]\s*=\s*[-+]?\d|\w+\^\d")


def strip_html(text: str) -> str:
    return HTML_TAG_RE.sub("", text)


def add(bucket: list[str], location: str, message: str) -> None:
    bucket.append(f"{location}: {message}")


def require_str(card: dict[str, Any], key: str, location: str, errors: list[str]) -> str:
    value = card.get(key)
    if not isinstance(value, str) or not value.strip():
        add(errors, location, f"missing non-empty string field '{key}'")
        return ""
    return value.strip()


def validate_tags(value: Any, location: str, errors: list[str]) -> None:
    if value in (None, ""):
        return
    if not isinstance(value, str):
        add(errors, location, "tags must be a string")
        return
    for tag in value.split():
        if not TAG_RE.fullmatch(tag):
            add(errors, location, f"invalid tag '{tag}'")


def validate_text(text: str, location: str, errors: list[str], warnings: list[str]) -> None:
    cleaned = strip_html(text).strip()
    if AMBIGUOUS_RE.search(cleaned):
        add(warnings, location, "possible ambiguous pronoun or missing antecedent")
    if ROUGH_PT_RE.search(cleaned):
        add(warnings, location, "possible PT-BR spelling/accent issue")
    if SOURCE_LABEL_RE.search(cleaned):
        add(errors, location, "source-material reference is disallowed; state the rule or example directly")
    if "\\[" in text and "\\]" in text:
        block = text[text.find("\\[") : text.rfind("\\]") + 2]
        if "\n" in block:
            add(errors, location, "MathJax block contains a real newline; use <br>")
    stripped_math = re.sub(r"\\\(.*?\\\)|\\\[.*?\\\]", "", text, flags=re.S)
    if MATHISH_RE.search(stripped_math):
        add(warnings, location, "possible formula outside MathJax delimiters")


def validate_front(front: str, location: str, errors: list[str], warnings: list[str]) -> None:
    if front.count("?") > 1 or COMPOUND_PROMPT_RE.search(front):
        add(errors, location, "possible overloaded prompt with more than one question")
    vague = re.search(r"\b(o que voce sabe|o que você sabe|fale sobre|explique tudo|resuma)\b", front, re.I)
    if vague:
        add(errors, location, "prompt is too vague for a clean retrieval task")
    validate_text(front, location, errors, warnings)


def validate_back(back: str, location: str, errors: list[str], warnings: list[str]) -> None:
    cleaned = strip_html(back).strip()
    if BULLET_RE.search(cleaned):
        add(warnings, location, "answer contains a list; split unless the prompt asks for a capped list")
    if len(cleaned) > 260:
        add(warnings, location, "answer is long; move explanation to extra or split cards")
    if cleaned.count(".") >= 2:
        add(warnings, location, "answer may contain multiple facts")
    if len(cleaned.split()) > 8 and COMPOUND_BACK_RE.search(cleaned):
        add(warnings, location, "answer may be compound; check one-idea rule")
    validate_text(back, location, errors, warnings)


def validate_cloze(text: str, location: str, errors: list[str], warnings: list[str]) -> None:
    matches = list(CLOZE_RE.finditer(text))
    if not matches:
        add(errors, location, "cloze card must contain at least one valid {{cN::...}} deletion")
    leftovers = CLOZE_RE.sub("", text)
    if "{{" in leftovers or "}}" in leftovers:
        add(errors, location, "malformed cloze syntax")
    for match in matches:
        hidden = strip_html(match.group(2)).strip()
        if not hidden:
            add(errors, location, "empty cloze deletion")
        if len(hidden.split()) > 8:
            add(warnings, location, f"cloze deletion may be too broad: '{hidden}'")
    validate_text(text, location, errors, warnings)


def validate(data: dict[str, Any]) -> tuple[list[str], list[str], dict[str, int]]:
    errors: list[str] = []
    warnings: list[str] = []
    counts = {"basic": 0, "reversed": 0, "cloze": 0}

    if not isinstance(data.get("deck_name"), str) or not data["deck_name"].strip():
        add(errors, "root", "missing non-empty deck_name")
    output_path = data.get("output_path")
    if not isinstance(output_path, str) or not output_path.strip().endswith(".apkg"):
        add(errors, "root", "output_path must be a non-empty .apkg path")
    elif not Path(output_path).is_absolute():
        add(errors, "root", "output_path must be absolute")

    for section in ("basic", "reversed", "cloze"):
        cards = data.get(section, [])
        if cards is None:
            cards = []
        if not isinstance(cards, list):
            add(errors, "root", f"{section} must be an array")
            continue
        counts[section] = len(cards)
        for index, card in enumerate(cards, 1):
            location = f"{section}[{index}]"
            if not isinstance(card, dict):
                add(errors, location, "card must be an object")
                continue
            validate_tags(card.get("tags", ""), location, errors)
            extra = card.get("extra", "")
            if extra is not None and not isinstance(extra, str):
                add(errors, location, "extra must be a string")
            elif isinstance(extra, str) and extra:
                validate_text(extra, f"{location}.extra", errors, warnings)

            if section in {"basic", "reversed"}:
                front = require_str(card, "front", location, errors)
                back = require_str(card, "back", location, errors)
                if front:
                    validate_front(front, f"{location}.front", errors, warnings)
                if back:
                    validate_back(back, f"{location}.back", errors, warnings)
            else:
                text = require_str(card, "text", location, errors)
                if text:
                    validate_cloze(text, f"{location}.text", errors, warnings)

    if sum(counts.values()) == 0:
        add(errors, "root", "no cards found")
    return errors, warnings, counts


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("json_path")
    parser.add_argument("--warnings-as-errors", action="store_true")
    args = parser.parse_args()

    path = Path(args.json_path)
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        print(f"ERROR root: could not read JSON: {exc}", file=sys.stderr)
        return 1
    if not isinstance(data, dict):
        print("ERROR root: JSON must be an object", file=sys.stderr)
        return 1

    errors, warnings, counts = validate(data)
    for warning in warnings:
        print(f"WARNING {warning}", file=sys.stderr)
    if args.warnings_as_errors:
        errors.extend(warnings)
    for error in errors:
        print(f"ERROR {error}", file=sys.stderr)
    if errors:
        return 1
    total = sum(counts.values())
    print(f"OK quality gate passed: {total} notes ({counts['basic']} basic, {counts['reversed']} reversed, {counts['cloze']} cloze)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
