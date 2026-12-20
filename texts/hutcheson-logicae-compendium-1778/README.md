# Hutcheson, *Logicae compendium* (Glasgow 1778)

Page transcription of the Glasgow reprint of 1778, made for the edition `hutcheson-logicae-compendium-1778`. Liberty Fund's copy text is the first edition (Glasgow 1756); archive.org has no copy of it, and HathiTrust and Google Books are closed to this collection.

| File | Scans | Copy | Contents |
|---|---|---|---|
| `LOG78.json` | 109 | ECCO film, archive.org bim_eighteenth-century_logicae-compendium-prae_hutcheson-francis_1778 | half-title, title, *De philosophiae origine*, Prolegomena, Parts I–III, *Appendix de locis, fallaciis, et methodo* |

Scan = page of the item's PDF = image (leaf) + 1. Printed page = scan − 4 from scan 5. Scans: 1 half-title; 3 title (Glasguae, excudebat Andreas Foulis, 1778); 5–15 the dissertation *De philosophiae origine* (pp. 1–11); 17–19 Prolegomena; 20–41 Part I; 42–58 Part II; 59–92 Part III; 93–108 the Appendix (pp. 89–104). Scans 2, 4, 16 and 109 are blank.

## Method

- The copy: a dark film with show-through and pencil marks. The PDF is rendered by `tools/transcription/render2.py`.
- Claude Sonnet subagents read each page image by `tools/transcription/TRANSCRIBE_PROMPT_HUTLAT.md` (one prompt for the three Hutcheson volumes), in a pilot (scans 1–8, 28–31) and 5 batches of about 20 scans. Diplomatic: long s as ſ, line breaks and line-end hyphens kept, italics marked. Markers: `<<DISS>>`, `<<LOGICA>>`, `<<PARS n>>`, `<<CAP n>>`, `<<H>>`, `<<P>>`; passages set side by side (the definitions of the predicables in Part I, syllogisms in Part III; scans 29–31, 80, 83–85) as `<<COLS>>`, `<<COL2>>`, `<<COLEND>>`; the edition prints the left column, then the right.
- Second reading (`tools/transcription/CHECK_PROMPT_HUTLAT.md`): Claude Opus read every page again against the image, in 5 batches of about 22 scans. 66 corrections: punctuation 20, markers 11, long s 8, words 5, Greek 4, accents 1, other 17. Applied by `tools/transcription/apply_check_praedae.py --vol LOG78`.
- Fixed by hand: two words with letters of two scripts (scans 10 and 15).
- Checks (`tools/transcription/qc_hutlat.py LOG78`): every scan has a file; printed pages in sequence; the markers; parts and chapters in order; columns; catchwords against the next page's first word (none differ); marks of doubt. Shingles against archive.org's OCR of the film (`tools/transcription/qc_shingle.py LOG78`): median 0.52. On the darkest pages (24, 26, 47, 48, 50, 52, 55, 80, 90, 91) the OCR holds no words or only noise.
- 3 marks of doubt remain, under dark patches: [...] (scan 25), [definitiones?] (34), [?] (36).

## The print

- Part I has no chapter IV: the print goes from CAP. III (p. 23) to CAP. V (p. 28). Liberty Fund's ch. 4 stands inside ch. 3 here (unit I.3).
- The chapters of the Logic have no titles in the print, except where a heading stands in the text. The edition names an untitled chapter by its first words.
