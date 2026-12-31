# Thomasius, *Von der Macht der weltlichen Obrigkeit ihren Unterthanen ein fleißiges Kirchen-Gehen anzubefehlen* (Halle: Renger, 1725)

Page transcription made for the edition `thomasius-kirchengehen-1725`.

| File | Scans | Copy | Contents |
|---|---|---|---|
| `KIR25.json` | 32 | Staats- und Stadtbibliothek Augsburg copy (Enc 711-3), digitized by the Bayerische Staatsbibliothek, archive.org 11246029bsb (scans 189–220) | The III. Handel of Thomasius, Vernünfftige und Christliche aber nicht Scheinheilige Thomasische Gedancken und Erinnerungen über allerhand Gemischte Philosophische und Juristische Händel, Dritter Theil (Halle im Magdeburgischen: Renger, 1725), pp. 177–208: eight §§. |

Scan = archive.org page image n + 1 (https://archive.org/download/<item>/page/n<scan - 1>.jpg); printed page = scan - 12; scans 189 and 220 are shared with the II. and IV. Handel.

## Method

- Claude Sonnet subagents read each page image by `tools/transcription/TRANSCRIBE_PROMPT_THOESS.md`, one prompt for the six essays, in a pilot and batches of about 15 scans. Diplomatic: long s as ſ, line breaks and line-end hyphens kept, italics marked.
- Second reading (`tools/transcription/CHECK_PROMPT_THOESS.md`): Claude Opus read every page again against the image, in 2 batches. 272 corrections: words 17, punctuation 220, long s 15, accents 4, italics 7, markers 2, other 7. Applied by `tools/transcription/apply_check_praedae.py --vol KIR25`.
- Checks (`tools/transcription/qc_thoess.py KIR25`): every scan has a file; printed pages in sequence; the markers in order; § numbers in sequence; catchwords; side notes, footnotes and marks of doubt. Share of a page's 8-letter sequences found in archive.org's djvu OCR of the same scan: median 0.91, lowest 0.85.
- 8 § markers, 1–8, in sequence. 9 side notes. 2 marks of doubt.
- Catchwords: none differ from the next first word.
- J27 (2026-12-31), open problem 25.7: every word in "I" (`tools/transcription/thoess_ij.py`) was read for its face by Claude Opus on a crop of the page image (`tools/transcription/IJ_PROMPT_THOESS.md`). 8 words in "I" corrected to "J" (Jch 4, Jn 1, Jn-|halt 1, Jhr 1, Jnſiegel 1); 7 roman "I" stay. Corrections recorded in `tools/transcription/thoess_fix.py`. Words in "J" were not read.

## The print

- Most second-reading changes are commas the first reading had given as virgules. The print uses commas.
