# Hutcheson, *Synopsis metaphysicae* (Glasgow 1744)

Page transcription of the second edition, *editio altera auctior*, Liberty Fund's copy text, made for the edition `hutcheson-synopsis-metaphysicae-1744`.

| File | Scans | Copy | Contents |
|---|---|---|---|
| `MET44.json` | 132 | ECCO film, archive.org bim_eighteenth-century_synopsis-metaphysicae-o_hutcheson-francis_1744 | title, *Capitum argumenta*, errata, Parts I–III |

Scan = page of the item's PDF = image (leaf) + 1. Printed page = scan − 8 from scan 9, except where the copy is misbound: pp. 119–120 (scans 119–120) are bound between pp. 110 and 111 (scans 118 and 121); scans 121–128 are pp. 111–118, scans 129–131 pp. 121–123. The edition puts the pages back in printed order. Scans: 1 title; 3–7 *Capitum argumenta* (pp. iii–vii); 8 errata; 9–53 Part I, *Ontologia* (pp. 1–45); 54–92 Part II, the human mind (pp. 46–84); 93–131 Part III, God (pp. 85–123). Scans 2 and 132 are blank.

## Method

- The copy: the British Library copy, a clear film. On many pages the film cuts the outer edge with a strip of the facing page; that strip is left out, and letters it hides are read from the sense.
- Claude Sonnet subagents read each page image by `tools/transcription/TRANSCRIBE_PROMPT_HUTLAT.md`, in a pilot (scans 1–12) and 6 batches of 20 scans. Diplomatic: long s as ſ, line breaks and line-end hyphens kept, italics marked, side notes with the body line they stand beside. Markers: `<<ARGUMENTA>>`, `<<ERRATA>>`, `<<TEXTUS>>`, `<<PARS n>>`, `<<CAP n>>`, `<<H>>`, `<<P>>`.
- Second reading (`tools/transcription/CHECK_PROMPT_HUTLAT.md`): Claude Opus read every page again against the image, in 7 batches of about 19 scans. 151 corrections: words 53, italics 27, long s 14, punctuation 11, markers 10, accents 4, line-end hyphens 2, other 30; 33 side notes read again whole. Applied by `tools/transcription/apply_check_praedae.py --vol MET44`.
- Fixed by hand after the second reading: "poſſe" for "posſe" (scans 100, 107); "diti" for "diMti" (111); "veroſimil" (34); a run-in "3." that the readers had set as a new paragraph (38).
- Checks (`tools/transcription/qc_hutlat.py MET44`): every scan has a file; printed pages in sequence after the misbinding; the markers; parts and chapters in order; catchwords against the next page's first word (5 differ: two catchwords "CAPUT" over a heading "CAP.", and three at the misbound leaves); 206 side notes; marks of doubt. Shingles against archive.org's OCR (`tools/transcription/qc_shingle.py MET44`): median 0.78, lowest 0.51.
- 15 marks of doubt remain, where the strip of the facing page hides the edge of the page: [?] for a letter, [...] for lost letters, [word?] for a reading from the sense (scans 26, 37, 41, 43, 44, 55, 57, 60, 67, 76, 79, 80).

## The print

- Side notes head most paragraphs. The edition cuts the text into units at the side notes (`tools/transcription/hutlat_data.py`): each side note opens a unit at the nearest sentence start. Three units start inside a sentence, after a colon or semicolon (II.2.3, II.4.4, III.5.10).
- The errata (scan 8) are not applied to the text. They stand as unit Err.
- The additions of 1744 to the first edition (1742) are not marked in the print. Liberty Fund's translation marks them in square brackets.
