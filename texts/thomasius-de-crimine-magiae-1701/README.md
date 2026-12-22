# Thomasius, *Theses inaugurales de crimine magiae* (Halae Magdeburgicae [Halle]: Christoph Salfeld, 1701)

Page transcription made for the edition `thomasius-de-crimine-magiae-1701`.

| File | Scans | Copy | Contents |
|---|---|---|---|
| `MAG01.json` | 40 | Microfilm of the collection Witchcraft in Europe and America, archive.org per_witchcraft-in-europe-and-america_thomasius-christia_1701_965 (40 PDF pages) | The title page (scan 1), the Summaria (pp. 3–5), the theses, §§ 1–56 (pp. 5–39), and the praeses's letter to the respondent, dated 6 November 1701 (pp. 39–40). |

Scan = page of the item's PDF = printed page.

## Method

- Claude Sonnet subagents read each page image by `tools/transcription/TRANSCRIBE_PROMPT_THOESS.md`, one prompt for the six essays, in a pilot and batches of about 15 scans. Diplomatic: long s as ſ, line breaks and line-end hyphens kept, italics marked.
- Second reading (`tools/transcription/CHECK_PROMPT_THOESS.md`): Claude Opus read every page again against the image, in 3 batches. 226 corrections: words 50, punctuation 42, long s 20, accents 15, italics 5, hyphens 71, markers 2, Greek 1, other 20. Applied by `tools/transcription/apply_check_praedae.py --vol MAG01`.
- Checks (`tools/transcription/qc_thoess.py MAG01`): every scan has a file; printed pages in sequence; the markers in order; § numbers in sequence; catchwords; side notes, footnotes and marks of doubt. Share of a page's 8-letter sequences found in archive.org's djvu OCR of the same scan: median 0.84, lowest 0.58.
- 56 § markers, 1–56, in sequence. No side notes or footnotes. 11 marks of doubt on 7 scans.
- Catchwords: none differ from the next first word.

## The print

- Each summary ends with the number of its thesis. The summary of thesis LIV ends "§. IV."; it is taken as LIV.
- Liberty Fund sets the Summaria as side notes of the theses. The edition keeps them as one unit (Sum), as printed.
