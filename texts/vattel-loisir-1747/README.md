# Vattel, *Le loisir philosophique, ou pièces diverses de philosophie, de morale et d'amusement* (Dresde 1747)

Page transcription of two pieces of the collection: the *Essai sur le fondement du droit naturel, et sur le premier principe de l'obligation où se trouvent tous les hommes, d'en observer les loix* (the first piece), and the *Dissertation sur cette question: Si la loi naturelle peut porter la société à sa perfection, sans le secours des loix politiques* (the second). The edition `editions/vattel-essai-1747/` is built from it (`tools/transcription/essai_data.py`).

| File | Scans | Copy | Contents |
|---|---|---|---|
| `LOI47.json` | 68 pages (PDF pp. 19–86) | BCU Lausanne copy, Google Books [130TAAAAQAAJ](https://books.google.com/books?id=130TAAAAQAAJ), 332 PDF pages | Essai, printed pp. 3–70 |
| `LOI47.json` | 24 pages (PDF pp. 87–110) | the same copy | Dissertation, printed pp. 71–94, §§ 1–20 |

The title page reads "DRESDE 1747. chez GEORGE CONRAD WALTHER, LIBRAIRE DU ROI." The Liberty Fund edition of *The Law of Nations* (2008) gives Geneva.

## Method

- Claude Sonnet subagents, 17 pages each, read each page image (1300 px wide). Prompt: `tools/transcription/TRANSCRIBE_PROMPT_LOISIR.md`.
- Diplomatic rules: spelling, accents, capitals and punctuation as printed; long s as `ſ`; Vattel's quotation marks „ at the start of each quoted line kept; line breaks and line-end hyphens kept; italics as `<i>…</i>`.
- `body` has a marker line `<<§ n>>` where a numbered paragraph starts. `notes`: Vattel's footnotes, numbered remarks (1) and lettered references (a).

## Checks and limits

- The paragraph numbers run 1–41 as printed. The print has no 28 and no 32; the transcription keeps the numbers as printed.
- Catchwords: on 20 pages a reader wrote the catchword as the last body line as well. `essai_data.py` drops a last body line that repeats the catchword.
- Pages 24, 27, 28, 33 and 34 are heavily inked; some words were read from partial letters. Scan 62 has an ink blot over three italic Latin words; the Zürich copy gives them.
- Checked against a second copy (2026-11-20): the Zentralbibliothek Zürich copy (25.933) on e-rara ([IIIF manifest](https://www.e-rara.ch/i3f/v20/17961846/manifest)). Its title page reads "à Geneve … Et Se Vend à Dresde : chez George Conrad Walther, 1747"; the setting of the Essai is the same. Claude Sonnet readers compared every page, line by line, at 2x enlargement (prompt: `tools/transcription/PAGE_CHECK_PROMPT_LOISIR.md`). 10,569 words; 20 misreadings, all corrected: 11 letters (e.g. "obéïr" for "obéir", "vûe" for "vue", three letters under the ink blot on scan 62), 9 punctuation marks (e.g. a missing hyphen in "autre-|chose", "„„Pourquoi" for "„Pourquoi"). Rate: 1.9 per 1,000 words. `LOI47.json` lists the corrections under `checked`.

## The Dissertation (2026-12-02)

- Scans 87–110 = printed pp. 71–94. The page images come from the editor's copy of the same PDF (OCRmyPDF text layer, 331 pages, without the first leaf); scan numbers follow the 332-page numbering above (`work/scans/pdf/LOI47.pdf` puts one blank leaf in front).
- Transcription: one Claude Sonnet reader, prompt `tools/transcription/TRANSCRIBE_PROMPT_LOISIR.md` (extended to the Dissertation).
- `tools/transcription/qc_pages.py LOI47`: printed page = scan − 16 on every page; the § markers run 1–20, each once, in order; every catchword leads into the next page; agreement with the PDF's Tesseract layer (words of six letters or more, folded) median 0.90, lowest 0.77.
- Second reading by Claude Opus against the same images (`tools/transcription/CHECK_PROMPT_PAGES.md`), all 24 pages, 3,308 words: 23 changes, no word misread. Eleven catchwords the first reader had also written as the last body line were dropped; five accents and spacings of punctuation; two Latin verse lines set in roman, not italic; three note calls written as printed, "(a)"; one missing space; one catchword fused into the last line.
- The Zürich copy was not compared for the Dissertation: e-rara refused automated requests on 2026-12-02.
