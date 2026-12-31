# Thomasius, *Abhandlung vom Recht Evangelischer Fürsten in Mittel-Dingen oder Kirchen-Ceremonien* (Halle, 1705)

Page transcription made for the edition `thomasius-mitteldingen-1705`.

| File | Scans | Copy | Contents |
|---|---|---|---|
| `MIT05.json` | 134 | archive.org ThomasensChristianAuserleseneUndInDeutschNochNieGedruckteSchriften1705854S.ScanFraktur (scans 78–211), bitonal scans | No. II of Thomasius, Auserlesene und in Deutsch noch nie gedruckte Schriften (Halle 1705): the section title (scan 78), the quotations of church ordinances and the Augsburg Confession (scan 79), chapter I with its Inhalt and §§ 1–17, chapter II with its Inhalt and §§ 1–12 (pp. 78–177, scans 80–179), Thomasius's Erinnerung to the respondent, dated the last day of August 1695 (pp. 177–204, scans 179–206), and the Zugabe (pp. 204–209, scans 206–211). |

Scan = archive.org page image n + 1 (https://archive.org/download/<item>/page/n<scan - 1>.jpg); printed page = scan - 2 from scan 80.

## Method

- Claude Sonnet subagents read each page image by `tools/transcription/TRANSCRIBE_PROMPT_THOESS.md`, one prompt for the six essays, in a pilot and batches of about 15 scans. Diplomatic: long s as ſ, line breaks and line-end hyphens kept, italics marked.
- Second reading (`tools/transcription/CHECK_PROMPT_THOESS.md`): Claude Opus read every page again against the image, in 9 batches. 340 corrections: words 164, punctuation 37, long s 14, accents 26, hyphens 3, markers 23, Greek 1, other 72. Applied by `tools/transcription/apply_check_praedae.py --vol MIT05`.
- Checks (`tools/transcription/qc_thoess.py MIT05`): every scan has a file; printed pages in sequence; the markers in order; § numbers in sequence; catchwords; side notes, footnotes and marks of doubt. Share of a page's 8-letter sequences found in archive.org's djvu OCR of the same scan: median 0.17, lowest 0.03.
- 45 § markers. The sequence breaks where a series begins (the II. Hauptstück, the Erinnerung, the Zugabe) and at scans 172, 176 and 209. 14 marks of doubt on 9 scans.
- Catchwords: one differs (scan 164, "Mu-" before "mit Muſic").
- J27 (2026-12-31), open problem 25.7: every word in "I" (`tools/transcription/thoess_ij.py`) was read for its face by Claude Opus on a crop of the page image (`tools/transcription/IJ_PROMPT_THOESS.md`). 1 word in "I" corrected to "J" (the heading "Jnhalt.", scan 80); 32 roman "I" stay (scan 211 read on a crop cut again a line higher, not by Claude Opus). "Item" on scan 116 prints like "Irem" (a broken t?) and stays "Item". Corrections recorded in `tools/transcription/thoess_fix.py`. Words in "J" were not read.

## The print

- Bitonal, trimmed scans.
- Scan 209: the print numbers the sixth article of the Zugabe "9." The unit follows the sequence (Z.6).
- Scans 172 and 176: "§. 22." and "§. 3." at the head of a paragraph of the Erinnerung cite the dissertation. They stay in the text.
- The OCR of these bitonal Fraktur scans is poor, so the 8-letter share is a weak check here.
