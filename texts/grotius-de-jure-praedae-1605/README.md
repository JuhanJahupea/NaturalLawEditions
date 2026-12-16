# Grotius, *De jure praedae commentarius*, ed. H. G. Hamaker (The Hague 1868)

Page transcription of Hamaker's print of Grotius's manuscript, made for the edition `grotius-de-jure-praedae-1605`.

| File | Scans | Copy | Contents |
|---|---|---|---|
| `HAM68.json` | 359 (20, 25–365, 367–383) | archive.org HugonisGrotiiDeJurePraedaeCommentariusByH.G.Hamaker (a Google scan) | the last page of Hamaker's Praefatio with his errata (scan 20), the text (pp. 1–341), the Documenta (pp. 343–359) |

Scan = page of the item's PDF = archive.org image (leaf) + 1. Scans: 20 Praefatio p. XII with the errata; 25–365 the text, chapters I–XV (chapter starts: I 25, II 31, III 55, IV 67, V 81, VI 83, VII 90, VIII 108, IX 146, X 151, XI 187, XII 228, XIII 291, XIV 324, XV 340); 367 the title "DOCUMENTA."; 369 Grotius's list of the documents he meant to append, then Hamaker's notes on where he found them; 370–383 the documents Hamaker printed. Not transcribed: the Praefatio pp. V–XI, the Conspectus operis, the blank leaves.

## Method

- Images: the item's PDF at 600 ppi, rendered by `tools/transcription/render2.py`. Bitonal: the bar of many e's is lost, so e can look like c.
- First reading: Claude Sonnet subagents read each page image by `tools/transcription/TRANSCRIBE_PROMPT_HAM68.md`, in 16 batches of about 23 scans. Diplomatic: line breaks and line-end hyphens kept, italics marked, Greek in its script. Footnote calls as `[^n]` with the figure as printed; notes as `{mark, text}` with Hamaker's bracketed additions kept; side notes as `{line, text}`. Markers: `<<TITULUS>>`, `<<CAP n>>`, `<<H>>` (other headings), `<<P>>`, `<<CORRIGENDA>>`, `<<DOCUMENTA>>`.
- Second reading (`tools/transcription/CHECK_PROMPT_HAM68.md`): Claude Opus read 101 pages again against the image, in 10 batches: the pages with the most Greek (50 Greek letters or more: 54 pages), the 30 pages with the most words the OCR lacks, the pages with marks of doubt, and the pages the first readers reported. 96 corrections (markers 31, words 18, Greek 18, italics 17, accents 8, other 4); the notes of 11 pages and the side notes of 13 pages replaced. Applied by `tools/transcription/apply_check_praedae.py --vol HAM68`.
- `tools/transcription/fix_praedae.py`: a `<<P>>` set at the start of a text line moved to its own line, the side notes below it moved down a line (16 pages).
- Checks (`tools/transcription/qc_praedae.py`): every scan has a file; printed pages in sequence; chapter markers in order; footnote calls against notes on each page; words of five letters or more that neither the item's OCR (same leaf and its neighbours) nor the Harvard copy's OCR (ledroitdeprised02hamagoog) has: 0.6% (289 of 51,014), most of them the OCR's own misreadings. A search for e read as c (a word with c whose form with e is in the Harvard OCR) found 4 words, all correct as transcribed.
- Marks of doubt left: 11, one each on scans 56, 95, 183, 188, 205, 207, 212, 213, 214, 245 and 328.

## The print

- Hamaker's errata (p. XII, scan 20) correct eleven readings and add a side note: they are applied in the edition, not in this transcription. "Rasalata" for "Rasalala" "et passim": pp. 181, 182 and 184 (scans 205, 206, 208).
- Chapter XIII is headed "CAPUT XII." (scan 291; corrected by the errata). Running heads: 7 have no point after "CAP" (scan 72 checked: as printed), one reads "PREDAE" (scan 121, as printed), one "DE JUR PRAEDA" (not checked).
- Footnotes with no call in the print: scan 52 note 3, 53 note 4, 71 notes 9 and 10, 257 note 6, 296 note 2. Scan 65 calls note 2 twice. Scan 257 prints the third note's figure as "2" (its call is 3). Misprints kept: "commodlssimum" (52), "licitnm" (56), "visissim" (180), "Belhum" (182, a note), "cnm" (278), "promisernnt" (304), "delcamus" (358), and others the second readers list in `work/tr/HAM68_check/`.
- Hamaker's notes that are all in brackets (his own identifications of quotations, with his own call): 44, kept here, left out of the edition.
