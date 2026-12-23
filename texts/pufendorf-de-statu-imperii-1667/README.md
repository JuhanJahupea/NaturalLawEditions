# Pufendorf (Severinus de Monzambano), *De statu imperii Germanici* ("Veronae" 1667)

Page transcription of a 1667 printing, made for the edition `pufendorf-de-statu-imperii-1667`.

| File | Scans | Copy | Contents |
|---|---|---|---|
| `PSI67.json` | 258 (7–264) | Staatsbibliothek zu Berlin, PPN575569220 (VD17 1:668379E), digitized 2008 | title, the letter to Laelius (Epistola), Index capitum, chapters I–VIII (pp. 1–234) |

Scan numbers are the image numbers of the SBB digitization (METS `PHYS_<scan>`, 271 images; `https://content.staatsbibliothek-berlin.de/dc/575569220-<8-digit scan>/full/max/0/default.jpg`). Scans: 7 title ("Veronae, apud Franciscum Giulium, M. DC. LXVII."); 8 its blank verso; 9–28 the Epistola (unnumbered); 29–30 the Index capitum; 31–264 the text, pp. 1–234 (page = scan − 30). Not transcribed: the binding, covers and endleaves (1–6, 265–271).

## Method

- The images are photographs of the open book. `tools/transcription/psi_crop.py` cuts each to one page (`work/pufendorf_statu/img/`); on 10 images the facing page's strip touches the type, and the cut keeps 760 px from the outer edge.
- Claude Sonnet read each page image by `tools/transcription/TRANSCRIBE_PROMPT_PSI67.md`, in a pilot (scans 7–18) and 13 batches. Diplomatic: long s as ſ, line breaks and line-end hyphens kept, italics marked, the -que sign as "q;", tildes as printed. Markers: `<<EPISTOLA>>`, `<<INDEX>>`, `<<TEXTUS>>`, `<<CAPUT n>>`, `<<§ n>>`.
- Second reading (`tools/transcription/CHECK_PROMPT_PSI67.md`): Claude Opus read every page again against the image, in 13 batches. It listed 1,097 changes. 77 that only took out the space after a comma or a stop were dropped (the lists as returned: `work/pufendorf_statu/tr/PSI67_check_raw/`). 1,020 were applied by `tools/transcription/psi_apply_check.py`: punctuation 953 (most of them an irregular space before a comma), words 25, accents 15, long s 12, italics 2, other 13.
- Checks (`tools/transcription/psi_qc.py`): every scan has a file; printed pages in sequence; the markers; the CAPUT markers at the pages of the Index; the §§ of each chapter in order, and as many as Bohun's English has (I 15, II 15, III 10, IV 9, V 28, VI 9, VII 10, VIII 10); catchwords against the next page's first word; shingles against the archive.org OCR of the Verona 1668 reprint (median 0.87, lowest 0.73).
- 15 marks of doubt remain in the file, under blots or faint letters ([?] for a letter, [word?] for a reading from the sense; scans 15, 52, 61, 94, 99, 124, 130, 153, 157, 159, 191, 255, 257). They were settled on the images for the edition (`tools/transcription/psi_data.py`, SETTLE, with the reason for each).

## The print

- p. 162 is printed "168" (scan 192).
- The title page reads "LIBBR VNVS" (for LIBER); p. 2 "Chersonesi Cimbricæ patrem" (for partem); p. 190 "uatura" with a turned n (the catchword has "natura"); p. 231 repeats "ctum" across the page turn; p. 123 "Saxoni," for Saxonici. Misprints are kept.
- Catchwords that differ from the next page: scan 142 "si ca-" (p. 113 opens "si eadem"). Scans 75 and 114 have no catchword.
- The letter to Laelius has one indented paragraph ("Vides jam, FRATRVM OPTIME", scan 26). The §§ have none inside them.
