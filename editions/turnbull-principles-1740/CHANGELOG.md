# Changelog: turnbull-principles-1740

Versions are MAJOR.MINOR. MAJOR goes up when a unit id is retired or takes a new meaning. MINOR goes up for any other change to the text, its layers or its reuse tables. Unit ids are the stable part of a citation. A retired id gets an entry in `aliases` in `edition.json`, and the viewer resolves it.

## 1.2 (2026-12-31)

- Text: the heads of the contents as 1740 prints them (TRIAGE J33, item 21.4). Broadie's "CHAPTER I." is "CHAP. I." in 1740 (13 heads), "SECTION I." is "SECT. I." (4), and "PART I Introduction." is "PART I." over "INTRODUCTION." (2, vol. I). 19 heads in 18 units of CnA and CnB. "INTRODUCTION." and "CONCLUSION." of vol. II stand as 1740 prints them. No gloss or reuse row moves.
- How found: `tools/transcription/tur_heads.py` cut the 21 heads from their leaves of the films. Claude Sonnet read them. The head of Part II was read again by Claude Opus on a taller crop. `HEADS` in `tools/transcription/tur_data.py` sets them. Error measured: the first reading missed "PART II." on a crop that was too short, 1 of 21. The other 20 readings agree with the OCR of both copies of each volume, which reads "CHAP." and "SECT.".
- Divergences (TRIAGE J33, item 21.6): a new layer against Hutcheson, 5 places, all "partly". *Inquiry* 2: Pref.6 at M1.1.23, II.7.5 at C2.2.14. *Essay on the Passions* 3: III.2.6 at M1.2.16, III.5.2 at M1.5.22, III.6.3 at M1.7.2. Severity 1: 3 places; severity 2: 2 places. Two have a confidence under 0.5 (M1.1.23 and M1.5.22, both 0.45); they are kept and carry their confidence.
- How found: `tools/transcription/tur_div.py`. Candidates for 44 paragraphs: where Turnbull copies Hutcheson (the reuse rows), where he names him, and the 30 paragraphs nearest either work by vocabulary. 71 pairs (*Inquiry* 21, *Essay* 50) were screened by Claude Sonnet: 32 treat the same question (26 follows, 6 partly, none diverges), 39 do not. Claude Opus read the 32 with both passages and kept 5. The passes are `passes/divergences-hutcheson-inquiry-1726.json` and `passes/divergences-hutcheson-passions-1728.json`; `tools/convert_turnbull.py` writes `layers/divergences.json`.
- Error measured: of the screen's 6 "partly" pairs, Claude Opus kept 3. Of its 26 "follows" pairs, Claude Opus found 2 to differ in part.
- Not compared: the 39 pairs the screen found to treat other questions were not read again. Paragraphs outside the 44 were not screened. Hutcheson's *System of Moral Philosophy* (1755) is left out: it was printed after Turnbull's death. The Hutcheson texts were read as they stood on 2026-12-31.

## 1.1 (2026-12-30)

- Reuse: 12 rows towards Turnbull's own earlier books (TRIAGE J31, item 12.9). The *Philosophical Enquiry concerning the Connexion betwixt the Doctrines and Miracles of Jesus Christ* (1731; the collection holds the 3rd ed. of 1739): 8 rows, in C4.24.5, C4.24.11 and C4.24.14, from P2.7.2, P2.8.1–3 and P3.4.10. The *Treatise on Ancient Painting* (1740): 4 rows, in M1.1.34, M1.5.4 and C3.2.13, from C7.17, C7.38, C7.39 and C7.43. All are close paraphrases of twelve words or more.
- How found: `tools/transcription/tel_reuse.py --suggest` (content-word 4-grams, then word alignment, against the eight editions of Turnbull's other works; third texts that both quote left out); every candidate read with both passages by Claude Opus on 2026-12-22 (`work/turnbull_life/reuse/principles_suggested.json`). `tools/transcription/tur_turnbull_rows.py` places the passages in the text and writes the two passes. No error rate was measured: the 12 rows are all the candidates kept.
- Not compared: the Principles against the 1731 and 1732 printings of the *Enquiry*. Two of the *Enquiry* passages (P2.8.3, P3.4.10) are not in 1731: 1732 adds them (the changes layer of turnbull-miracles-1739, version 1.1).
- The text is not changed.

## 1.0 (2026-12-22)

First version. Built by `tools/transcription/tur_data.py`, `tools/transcription/tur_edition.py` and `tools/convert_turnbull.py`.

- Base: London 1740, two volumes, in Alexander Broadie's text as Liberty Fund prints it (2005), from the Online Library of Liberty XML (titles 1342, 1822). Broadie takes in the errata of vol. 1, corrects manifest misprints and keeps the spelling. His introduction, notes, bracketed additions, bibliography and index are left out.
- QC: the text against the OCR of two copies of each volume (ECCO films; the Boston Public Library copy of vol. 1): 0.948 of the words match. 114 places where both copies agree against the text were read on the images. 37 slips of the XML, changes of wording or spelling with no erratum behind them, are restored from the print (`provenance/PLAN.md`).
- Units: the title pages (TitA, TitB, TitC); the dedication (Ded), epistle dedicatory (Ep.1–5) and prefaces (Pref.1–21, PrefC.1–5); vol. 1 Part I (M1), Part II (M2) and the Conclusion with its corolaries (MC), by chapter and paragraph; the advertisement (Adv); vol. 2's Introduction (C0) and Sections I–IV (C1–C4), by proposition, corolary or query (numbered in sequence) and paragraph; the contents of each volume (CnA, CnB). A paragraph under 300 characters joins the next. 1,045 units; 417 notes; 293 margins. Page links go to the ECCO films on archive.org.
- Reuse (`tools/transcription/tur_reuse.py`): shared wording against every edition of the collection and the Latin of Cicero and Seneca; 192 candidates read. Cicero 117 rows, Seneca 10, Hutcheson's *Essay on the Passions* 27, his *Inquiry* 5. Quotations both texts take from a common source are left out.
- Glosses: 803 English translations of the Latin and Greek in the text and notes (Claude Sonnet).
- No divergences and no English layer: the text is English.
