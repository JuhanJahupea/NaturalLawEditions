# Thomasius, *Ob Ketzerey ein straffbares Verbrechen sey?* (Halle, 1705)

Page transcription made for the German translation layer of the edition `thomasius-an-haeresis-1697` (`tools/transcription/hae_de.py`).

| File | Scans | Copy | Contents |
|---|---|---|---|
| `HAE05.json` | 98 | archive.org 11129540bsb (scans 214–311), Munich copy (BSB), colour scans | No. III of Thomasius, *Auserlesene und in Deutsch noch nie gedruckte Schriften* (Halle 1705), the German of *An haeresis sit crimen?* (1697): the section title (scan 214), the dialogue between Orthodoxus and Christianus in twelve sections (pp. 211–294, scans 215–298), the "Inhalt dieses Tractats" (pp. 294–300, scans 298–304), and the praeses's "Erinnerung" to the respondent, dated 11 July 1697 (pp. 301–307, scans 305–311). |

Scan = archive.org page image n + 1 (https://archive.org/download/<item>/page/n<scan - 1>.jpg); printed page = scan - 4 from scan 215 (p. 211) to 311 (p. 307); p. 230 (scan 234) is printed "203"; scan 214, the section title, has no number.

## Method

- Page crops of the printed area (`hae_de.py crops`), from the item's full-size page images.
- First reading: Claude Sonnet subagents read each crop by `tools/transcription/TRANSCRIBE_PROMPT_HAE05.md`, in 5 batches of 19 or 20 scans. Diplomatic: long s as ſ, line breaks and line-end hyphens kept, misprints as printed.
- Long s: the reader of scans 234–253 wrote round s throughout. `hae_de.py longs` restored long s there: 860 letters, each word by its most frequent form on the other pages and in MIT05 (the same volume), and 131 words found nowhere by rule. The checker found no fault in s and ſ on three of these pages (234, 248, 252).
- Comparison of the first reading with the item's OCR (`hae_de.py compare`): 15,395 of 20,160 words (76%) are the same word at the same place in the OCR; median page share 0.83. 12 pages have a share under 0.6 and get no check from the OCR.
- Second reading (`tools/transcription/CHECK_PROMPT_HAE05.md`, `hae_de.py check`): Claude Opus read 32 whole pages against the image: the 12 pages the OCR does not check, the 10 with the most doubts, and 10 drawn at random (8 from all pages, 2 from scans 234–253). It also read 21 single places on other pages: misprints the readers report that the OCR lacks, and near misses where the OCR has a common word. 7 changes on the pages (other 1, punct 2, word 4), 1 footnote corrected, 1 of 21 places wrong. Applied by `hae_de.py apply`.
- Error measured on the 10 pages drawn at random (2,215 words): 0 changes in the text, 2 in the signatures.
- Checks (`hae_de.py qc`): every scan has a file; printed pages in sequence; the markers in order (§§ 1–12 in sequence); catchwords; footnote calls; marks of doubt (0).

## The print

- Scan 234: p. 230 is printed "203".
- Scan 230: note (e) is printed with no call in the text.
- Catchwords that differ from the next page, as printed: scan 234 "ſpre-" before "der ſprecher"; 251 "noch" before "doch"; 278 "Aber" before "Wer".
- Scan 229: the signature is read "R"; by the gatherings p. 225 is P 1. The Fraktur letter is not clear in the scan. Left as read.
- Misprints confirmed by the OCR or by the checker stay as printed (for example "Gottesläſternng", scan 217; "Rechgläubigkeit", 244; "anch", 290; "Sreitfrage", 260).
