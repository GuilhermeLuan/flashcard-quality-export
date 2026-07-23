# Flashcard Quality Rubric

Use this rubric before drafting and again before export.

## Research Basis

- EducateAI's flashcard guide centers the workflow on a clean retrieval task: one concept per card, recall over recognition, short answers, revision of weak cards, and AI-generated cards verified against the source.
- Wozniak's SuperMemo rules add the strongest formulation constraints: understand before memorizing, build basics first, apply the minimum information principle, use cloze deletion for compact textbook conversion, and avoid large unordered sets or enumerations.
- Matuschak frames prompt writing as task design: prompts should be focused, precise, consistent across reviews, tractable, and effortful without giving away the answer.
- The Anki manual defines cloze behavior: each cloze number makes a card, same-number deletions hide together, hints use `{{c1::answer::hint}}`, and the `Extra` field is for usage notes or supporting context.
- Spaced-repetition and retrieval-practice sources support the operating principle: testing plus spacing helps retention, and adaptive schedules work best when the prompt itself is worth reviewing.

Source URLs:

- https://blog.educate-ai.com/en/how-to-create-flashcards-modern-methods-tips-tools-for-effective-learning
- https://www.supermemo.com/en/blog/twenty-rules-of-formulating-knowledge
- https://andymatuschak.org/prompts/
- https://docs.ankiweb.net/editing.html#cloze-deletion
- https://ncase.me/remember/
- https://arxiv.org/abs/1712.01856

## Non-Negotiables

Every card must pass these checks:

1. One idea: one concept, fact, distinction, rule, step, or trap. Split `causas + efeitos + exemplos`, `vantagens + desvantagens`, and multi-clause definitions.
2. Active recall: the front must require remembering, not recognizing. Avoid `V/F`, `complete a frase` without context, and `o que você sabe sobre...`.
3. Clear target: the learner should know exactly what kind of answer is expected. Use cues like `qual termo`, `qual consequência`, `em qual situação`, or `por que`.
4. Short graded answer: the `back` or hidden cloze answer should be as short as possible while still correct. Put explanation in `extra`.
5. Source-grounded: do not invent facts. If the source is ambiguous, either make an `unsure` note for the user or omit the card.
6. Context enough: avoid pronouns and floating references such as `isso`, `esse processo`, or `tal conceito` unless the antecedent is visible in the same prompt.
7. Portuguese correct: revise spelling, accents, concordance, punctuation, capitalization, and technical terms. Rewrite rough notes into formal PT-BR.
8. No hidden overload: if the answer needs a list, prefer separate cards; if a list is unavoidable, cap it at 3 items and specify the count in the prompt.
9. Self-contained wording: never refer to the origin of the content with labels such as `nas notas`, `nas anotações`, `na fonte`, `no material` or equivalents. State the rule, caveat, or example directly.

## Card Patterns

Basic:

- Front: `Qual é a finalidade de X em Y?`
- Back: one concise answer.
- Extra: example, caveat, mnemonic, content paraphrase, or exam trap. Do not label it as coming from notes, a source, or study material.

Cloze:

- Good for definitions with one missing anchor, formulas, comparisons, and exact terms.
- Hide the smallest useful unit: `{{c1::B-Tree}}` is better than hiding a whole sentence.
- Use hints when ambiguity would create guessing: `{{c1::B-Tree::tipo de indice}}`.
- Do not cloze so much text that the card becomes rereading.

Reversed:

- Use for vocabulary, acronyms, symbol-to-meaning pairs, and true two-way mappings.
- Do not reverse causal, procedural, or explanatory cards unless both directions are natural.

## Source-Specific Rules

Caderno de erros:

- Start from the mistake trigger.
- Ask for the corrected rule, contrast, or decision cue.
- Include the user's wrong intuition in `extra` only when it helps prevent recurrence.

Concurso and exam prep:

- Preserve traps, exceptions, default values, and wording distinctions.
- Keep examples from the source visible when the user asks to cite examples or when they disambiguate the rule.
- Prefer many small cards over one broad summary when a definition has multiple facets.

Procedures and formulas:

- Split purpose, inputs, order, key step, formula, and common error.
- For formulas, use MathJax delimiters when needed and include one application card if the source has an example.

Languages and grammar:

- Use contextual sentences instead of isolated translations when possible.
- Preserve accent-sensitive distinctions and compare confusing forms explicitly.

## Omission Log

Keep a brief omission log while drafting:

- `omitted_low_yield`: source details intentionally left out.
- `omitted_duplicate`: details represented by another card.
- `omitted_unclear`: source fragments too incomplete or ambiguous.
- `needs_user`: cards blocked by missing context or low confidence.

Use the log to answer follow-ups like `oq vc deixou de fora?` and to patch the same JSON/deck rather than restarting.

## Pre-Export Checklist

Before exporting, verify:

- No card asks two questions.
- No card has an answer longer than needed.
- No card grades examples and definitions at the same time unless the prompt asks for both.
- No cloze deletion hides a vague or oversized phrase.
- Every important source section is covered or logged as omitted.
- PT-BR is polished: `você`, `não`, `está`, `técnica`, `política`, `econômico`, `por que`/`porque`/`por quê`/`porquê` are checked when relevant.
- No `front`, `back`, `text`, or `extra` refers to notes, annotations, a source, or study material; rewrite those phrases as direct content.
- Tags are useful but not noisy.
- Output filename is safe and does not overwrite a deck accidentally.
