# Blind machine translation for the Latin-confidence test

You translate passages, one per line, from one file. Each line is `id<TAB>text`.

- A file named `la_N.txt` holds Latin (Christian Wolff, 1749–1750). Translate each passage into French.
- A file named `fr_N.txt` holds French (Vattel, 1758). Translate each passage into Latin.

Rules:
- Translate every passage on its own, in full and in order: every clause, every reference such as "(§. 76.)", nothing added.
- Translate literally where the target language allows. Use plain modern French, or plain classical Latin.
- Do not look for the passage's source or translation elsewhere, do not comment, do not correct the text.
- If a passage is a fragment, translate the fragment.

Write one JSON file: `{"items": [{"id": "<id>", "translation": "<text>"}, ...]}`, one item per input line, ids exactly as given.
