# Changelog: mackintosh-vindiciae-1791

Versions are MAJOR.MINOR. MAJOR goes up when a unit id is retired or takes a new meaning. MINOR goes up for any other change to the text, its layers or its reuse tables. Unit ids are the stable part of a citation. A retired id gets an entry in `aliases` in `edition.json`, and the viewer resolves it.

## 1.2 (2026-12-29)

Built by `tools/transcription/mvg_data.py`, `mvg_vg12.py write` and `tools/convert_mackintosh.py`. The text does not change.

- New layer `changes-1791-1st-2nd` ("1st and 2nd editions"): the readings of the first edition (London, April 1791) and the second, "corrected" (London, July 1791), against this text, the third (August 1791). One layer holds both prints; each card names the print that differs and links to its page. 331 items.
- Dated by the 2nd edition: changed in the 2nd edition 160, added 32 (8 of them the notes the 1st lacks), dropped 26; changed in the 3rd edition 58, added 20, dropped 7; changed in the 2nd and in the 3rd 5; the 2nd alone differs 23, in misprints and spellings ("finishing", "change", "rein", "and and", "in in", "favored").
- One item each, "added in the 3rd edition": Section VI (S6.1 to S6.11, pp. 353 to 378), the advertisement to the third edition, the paragraph of pp. \*203 to \*205 (S3.28), the end of Section IV from "Happy if the example" (both prints end it at "the happiness of mankind." or "of humanity."), 7 notes, and "See also M. CONDORCET" at the end of the note to S2.12.
- Title pages: the 1st reads "By JAMES MACKINTOSH." and has no edition statement; the 2nd reads "THE SECOND EDITION, CORRECTED." The 1st's errata list (16 entries, on the page after the advertisement) is one item and is not applied. Where the 1st prints a word the errata correct, the layer gives the 1st's word ("Jacobites", "superciliously", "traduced"). The 1st ends Section V with a further line of Lucan.
- How it was found: each part of a unit aligned word by word with two OCRs of each print (archive.org's and Tesseract's); 2028 places where an OCR differs. 448 places read on crops of the lines of both prints by Claude Sonnet (21 agents, with the passage readers); 93 of these readings and two whole-page copies checked by Claude Opus (6 agents), 21 corrected; 222 places the script had set aside, where an OCR reads other words, read by Claude Opus (9 agents), 62 of them with a change. 74 places where both OCRs of a print read the same other word were taken from the OCR; 4 of them were wrong (two lost lines, a signature, a word in the gutter) and are set right from the page images. Whole pages were read for the notes and paragraphs that an OCR does not find, the title pages, the advertisements and the last pages.
- Error measured on the round-1 sample: of 30 places the script judged OCR noise, 1 held a change ("perplex" for "perplexes"); of 15 where one OCR differs by a little, 3 ("or", "les", "not"); of 15 taken from both OCRs, 14 were right. All 4 changes were of the kind round 2 then read in full. Of the 30 sample places of the kind still left unread (no OCR reads another word), one held a change (the 1st's "M. Calonne", S4.30 note). Claude Sonnet's readings: in a sample of 25 places (50 readings) checked by Claude Opus, 6 were corrected, all in divided-word marks or punctuation, none in the words.
- Not compared: capitals, accents ("salariés", "Procès"), punctuation, italics, word division, and 10 readings with broken, turned or blotted letters ("twc", "arc", "nc", "aud"). Not read: 6 readings of a print that the readers could not settle (S1.39, S1.50, S2.5, S2.7, S3.20, S5.6: crops that miss the line, a cut top line), and 1284 places the script set aside as OCR noise. Where a card says a print "reads as 3rd ed.", that print was read there, or both its OCRs agree with the 3rd, or the script took the OCR's difference for noise.
- S4.30, the note marked †: all three prints set "Calonne, p. 383." as a note of its own, marked \*, at the foot of p. 249; text.json joins it to the note marked †. Not listed as a change. The 1st reads "M. Calonne" there: one item.
- Misprints of the earlier prints are given as printed; misprints of the 3rd stay in the text, and the layer shows the earlier prints' words ("But it may urged", S4.7: the 1st and 2nd read "may be urged").

## 1.1 (2026-12-24)

Built by `tools/transcription/mvg_data.py`, `mvg_edition.py`, `mvg_reuse.py` and `tools/convert_mackintosh.py`.

- The French: 41 places (the French quotations, titles and references of the text and the notes) read letter by letter on the page images of both copies of the third edition (`tools/transcription/mvg_fr_crops.py`), first by Claude Sonnet, then by Claude Opus where the first reading differs from the text or read one copy only (11). 6 corrections: "cœurs" and "Assemblée Nationale, 31 Aout" (S1.22 note), "salaries" without an accent (S1.45 note), no closing quotation mark after "ERREURS!" (S3.4 note), "M. M. d’Orleans" (S3.16), "ex parte, See" (S3.17). The rest reads as the text, the print's accents and misprints with it ("tous le sentiments", "pours"). Corrections now 50.
- Not shown: the note call after "Mirabeau" (S3.20; the edition does not mark note calls), and the paragraph that begins "Il en est d’autres" inside the note to S6.8 (a note is one paragraph in the format).
- Reuse: the two rows of Price's *Discourse on the Love of our Country* are set on the first edition (London 1789, p. 34), their words read on the page image of the ECCO film by Claude Opus. The table is `price-love-of-country-1789`; it replaces `price-love-of-country-1790`, the Boston reprint.
- Glosses: two glosses (S1.22, S1.45) follow the corrected words.

## 1.0 (2026-12-23)

First version. Built by `tools/transcription/mvg_data.py`, `mvg_edition.py` and `tools/convert_mackintosh.py`.

- Base: London 1791, the third edition, "with additions" (August 1791), in Donald Winch's text as Liberty Fund prints it (2006), from the Online Library of Liberty XML (title 1665). His introduction, notes, square brackets, chronologies and index are left out. Mackintosh's notes are kept. One of four editions of the volume (`provenance/PLAN.md`).
- Pages: the third edition's, placed on the leaves of the ECCO film (archive.org `bim_eighteenth-century_vindici-gallic-defenc_mackintosh-james-sir_1791_0`). The print's \*203 to \*205 and its numbers after them are kept; Winch numbers straight on.
- QC: the text against the OCR of two copies of the third edition (the film and the Osmania University copy), word by word (`tools/transcription/mvg_qc.py`). Two readings of the whole text for slips of the XML (Claude Sonnet, then Claude Opus), each proposal checked against both copies. 44 corrections: 30 references to Burke's *Reflections* given as the print gives them (Winch turns them into references to his own Burke), 14 slips of the XML. The print's own misprints are kept. One note of the print added. "Neckar" as the print spells it.
- Units: the title page, the two advertisements, the introduction, Sections I to VI, by paragraph. A paragraph under 300 characters joins the next. 218 units; 117 notes.
- Reuse (`tools/transcription/mvg_reuse.py`): 78 candidates read; 37 kept. Burke's *Reflections* (1790) 34, Price's *Discourse on the Love of our Country* 2, the Letter to Pitt 1.
- Glosses: 52 English translations of the Latin (27) and French (25) (Claude Sonnet).
