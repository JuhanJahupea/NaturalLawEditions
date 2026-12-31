# Thomasius, *Vorrede Von der Historie des Rechts der Natur bis auf Grotium; von der Wichtigkeit des Grotianischen Wercks/ und von dem Nutzen gegenwärtiger Ubersetzung* (Leipzig: Groschuff, 1707)

Page transcription made for the edition `thomasius-historie-naturrecht-1707`.

| File | Scans | Copy | Contents |
|---|---|---|---|
| `HNR07.json` | 45 | Staats- und Stadtbibliothek Augsburg copy (4 Stw 618), digitized by the Bayerische Staatsbibliothek, archive.org 11224313bsb (scans 13–57) | Thomasius's preface to the German translation Hugonis Grotii drey Bücher vom Rechte des Krieges und des Friedens (Leipzig 1707): the heading and the Kurtzer Begriff der Vorrede (pp. 1*–2*, scans 13–14), the preface in 31 numbered paragraphs (pp. 2*–45*, scans 14–57). |

Scan = archive.org page image n + 1 (https://archive.org/download/<item>/page/n<scan - 1>.jpg); printed page = scan - 12, with a star (1*-45*).

## Method

- Claude Sonnet subagents read each page image by `tools/transcription/TRANSCRIBE_PROMPT_THOESS.md`, one prompt for the six essays, in a pilot and batches of about 15 scans. Diplomatic: long s as ſ, line breaks and line-end hyphens kept, italics marked.
- Second reading (`tools/transcription/CHECK_PROMPT_THOESS.md`): Claude Opus read every page again against the image, in 3 batches. 152 corrections: words 62, punctuation 10, long s 19, accents 16, italics 1, other 44. Applied by `tools/transcription/apply_check_praedae.py --vol HNR07`.
- Checks (`tools/transcription/qc_thoess.py HNR07`): every scan has a file; printed pages in sequence; the markers in order; § numbers in sequence; catchwords; side notes, footnotes and marks of doubt. Share of a page's 8-letter sequences found in archive.org's djvu OCR of the same scan: median 0.31, lowest 0.12.
- 31 § markers, 1–31, in sequence. 32 side notes. No footnotes. No marks of doubt.
- Catchwords: none differ from the next first word.
- J27 (2026-12-31), open problem 25.7: every word in "I" (`tools/transcription/thoess_ij.py`) was read for its face by Claude Opus on a crop of the page image (`tools/transcription/IJ_PROMPT_THOESS.md`). 2 words in "I" corrected to "J" (Jtalien, scans 37 and 38; scan 37 read on a crop cut again a line higher, not by Claude Opus); 9 roman "I" stay. Corrections recorded in `tools/transcription/thoess_fix.py`. Words in "J" were not read.

## The print

- The copy has a reader's underlining and handwritten marginalia. The transcription leaves them out.
- The OCR of this Fraktur copy is poor, so the 8-letter share is a weak check here.
