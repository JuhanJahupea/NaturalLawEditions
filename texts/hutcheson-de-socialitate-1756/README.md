# Hutcheson, *De naturali hominum socialitate oratio inauguralis* (Glasgow 1756)

Page transcription of the Glasgow reprint of 1756, made for the edition `hutcheson-de-socialitate-1756`. Liberty Fund's copy text is the first print (Glasgow 1730); archive.org has no copy of it.

| File | Scans | Copy | Contents |
|---|---|---|---|
| `SOC56.json` | 41 | ECCO film, archive.org bim_eighteenth-century_de-naturali-hominum-soci_hutcheson-francis_1756 | the oration, pp. 1–39 |

Scan = page of the item's PDF = image (leaf) + 1 = printed page. The title page is wanting; scan 1 is p. 1, the heading of the oration. The oration ends with FINIS on p. 39. Scans 40–41 are blank.

## Method

- The copy: a clear film. A strip of the facing page shows at the edge of most pages; it is left out.
- Claude Sonnet subagents read each page image by `tools/transcription/TRANSCRIBE_PROMPT_HUTLAT.md`, in a pilot (scans 1–6) and 2 batches. Diplomatic: long s as ſ, line breaks and line-end hyphens kept, italics marked. Markers: `<<ORATIO>>`, `<<H>>`, `<<P>>`.
- Second reading (`tools/transcription/CHECK_PROMPT_HUTLAT.md`): Claude Opus read every page again against the image, in 2 batches. 13 corrections: words 8, italics 1, long s 1, accents 1, other 2. Applied by `tools/transcription/apply_check_praedae.py --vol SOC56`.
- Checks (`tools/transcription/qc_hutlat.py SOC56`): every scan has a file; printed pages in sequence; the markers; catchwords against the next page's first word (none differ); marks of doubt (none). Shingles against archive.org's OCR (`tools/transcription/qc_shingle.py SOC56`): median 0.98, lowest 0.90.

## The print

- The imprint is supplied: "[Glasguae (Glasgow): R. and A. Foulis], 1756".
- The oration has no section numbers. The edition numbers its 36 paragraphs (O.1–O.36).
