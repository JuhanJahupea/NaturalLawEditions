# Culverwell 1652: placing the errata

Culverwell's *Discourse of the Light of Nature* (London 1652) ends its front matter with a list of errata: "The most material escapes of the Impression, be pleased (Reader) thus to amend." Each entry gives a printed page, a line, the wrong words ("for ...") and the right ones ("read ..." or "r."), or "dele" (delete).

The input file holds, for each erratum, the text of the printed page as the EEBO-TCP keyers typed it (long s as ſ; `*...*` is italic; `⟦G12 non-Latin⟧` is a Greek or Hebrew word the keyers left out; `⟦G13 1 letter illegible⟧` a letter they could not read; `-` before a word break is a line-end hyphen), and the OCR lines of the scan of that page. The OCR is noisy, but its line numbers show where line l of the page falls (line 0 may be the running head; the count can be off by one or two).

For each erratum, find the words it corrects in the TCP text.

- `old`: the exact words of the TCP text the erratum replaces, copied character for character (ſ, `*`, `-`, `⟦...⟧` and spacing as in the input), with enough words around them that `old` occurs once on that TCP page.
- `new`: the same stretch as it reads after the correction, in the same notation (keep ſ, `*` and the context words; change only what the erratum changes).
- `page`: the TCP page number where `old` stands.
- Where the erratum names only the right reading ("read them as Gods"), find the words it must replace by sense and the line number, and say so in `note`.
- Where the TCP text already has the right reading (the keyers or the copy had it), give `old` = `new` and say so in `note`.
- Where you cannot place it, give `old` = "" and explain in `note`.
- `sure`: true when the line, the words and the sense agree; false otherwise.

Output one JSON file, written once:

```json
{"errata": [{"n": 1, "erratum": "p. 6. l. 16. for \"there that\" read \"their\"", "page": 22, "old": "...", "new": "...", "sure": true, "note": ""}]}
```

`n` counts the errata in input order from 1. Also give the erratum for p. 145 (n = 18) and say what you can of it from the errata page text; its Greek is not in the TCP text, so give `old` = "" unless the page shows the place.
