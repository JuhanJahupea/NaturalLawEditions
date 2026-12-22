# Thomasius, *Problema juridicum An haeresis sit crimen?* (Halae [Halle]: Christoph Salfeld, 1697)

Page transcription made for the edition `thomasius-an-haeresis-1697`.

| File | Scans | Copy | Contents |
|---|---|---|---|
| `HAE97.json` | 48 | Biblioteca Nazionale di Napoli copy, Google scan, archive.org bub_gb_tc8iWKzG2BEC (48 PDF pages) | The title page (scan 1), the dialogue between Orthodoxus and Christianus in twelve sections (pp. 1–40, scans 3–42), the Summaria dissertationis (pp. 40–42, scans 42–44), and the praeses's letter to the respondent, dated 11 July 1697 (four unnumbered pages, scans 45–48). |

Scan = page of the item's PDF; printed page = scan - 2 from scan 3 to 44; scans 45-48 (the praeses's letter) are unnumbered.

## Method

- Claude Sonnet subagents read each page image by `tools/transcription/TRANSCRIBE_PROMPT_THOESS.md`, one prompt for the six essays, in a pilot and batches of about 15 scans. Diplomatic: long s as ſ, line breaks and line-end hyphens kept, italics marked.
- Second reading (`tools/transcription/CHECK_PROMPT_THOESS.md`): Claude Opus read every page again against the image, in 3 batches. 255 corrections: words 43, punctuation 71, long s 22, accents 20, italics 55, hyphens 8, Greek 4, other 32. Applied by `tools/transcription/apply_check_praedae.py --vol HAE97`.
- Checks (`tools/transcription/qc_thoess.py HAE97`): every scan has a file; printed pages in sequence; the markers in order; § numbers in sequence; catchwords; side notes, footnotes and marks of doubt. Share of a page's 8-letter sequences found in archive.org's djvu OCR of the same scan: median 0.67, lowest 0.14.
- 12 section numbers, I–XII. 56 footnotes. 13 marks of doubt on 8 scans.
- Catchwords: three differ. Two are a hyphenated word and a speaker's letter. The third is scan 18, "VI." before the heading "IV." on scan 19.

## The print

- Scan 19: the print heads section VI "IV." The unit follows the sequence (S.6).
- Scan 41: note (a) has no call in the text. It is put with S.12.
- The letter (scans 45–48) is Latin with German quotations from Luther. Liberty Fund does not print it.
