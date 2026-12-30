# Changelog: aurelius-meditations-1742

Versions are MAJOR.MINOR. MAJOR goes up when a unit id is retired or takes a new meaning. MINOR goes up for any other change to the text, its layers or its reuse tables. Unit ids are the stable part of a citation. A retired id gets an entry in `aliases` in `edition.json`, and the viewer resolves it.

## 1.1 (2026-12-30)

Built by the scripts of 1.0 and `tools/transcription/mam_1749.py write` (new); `mam_data.py` changed (open problems, J23). Build order in `provenance/PLAN.md`, step 6.

- The note on IX.37 ("Others thus read the text: …") is left out. It is Moore and Silverthorne's note, made from the third erratum. 1742 prints these words only in the errata ("223 note. line ult."). Pp. 223 and 224 of the 1742 film have no such note and no call for it; 1749 has none either. The errata leaf, a unit, keeps the erratum. 336 notes.
- New layer `changes-1749` (variants): the changes of the second edition (Glasgow 1749), revised by the translators, dated by the third (1752). 107 items: 92 contractions written out ("do not" for "don’t" 74 times), 12 words changed ("for himself alone" for "only for himself", Life.1; "glide" for "run", X.6; numbers for the small letters of the note to X.8, as erratum 4 asks), 3 dropped ("his being", Life.8). How found: 1749 collated by script with the OCR of two copies (the ECCO film, the Google copy); the places the OCR could not settle read on crops of the page images, 344 by Claude Sonnet, 93 by Claude Opus; every contraction of 1742 looked up in the 1749 OCR. 1752, by script: it reads as 1749 at 101 items and is not found at 6. Error measured: of the 661 places the script settled as OCR errors, 157 were read in full and 2 hide a change (IX.27, the note to X.8); a random sample of 52 of the other 504 shows no hidden change of wording. Claude Opus read 63 of Claude Sonnet's places again and gives the same answer at 61; at the other 2 they read the same words. Not compared: 23 places the readers marked unsure, 4 parts the script could not align (XI.30–32, XII.25), the parts under six words, 23 contractions, the title page. Spelling, elisions, word division, stops, capitals and figures are not listed. Glasgow 1764 is not compared.
- Errata 1 and 2 stay in the text (I.7 "arguing", IX.30 "who perhaps"). What 1742 prints there ("confirming", "perhaps") is given in the description of `changes-1749`, not in a corrections layer: the viewer shows the items of every variants layer under the switch and labels of the first.
- Note marks: 1742's, in place of the editors' (anew on each page of their edition). Read on the page images of the 1742 film: the foot of all 170 pages with notes by Claude Sonnet; 14 whole pages by Claude Opus (12 samples, and the pages whose foot crop missed a mark, which Claude Sonnet read whole too). The two agree at every mark both read. `provenance/marks-1742.json`; 210 of the 336 marks change.
- The places where only the 1742 film reads otherwise (447): 292 settled by script; 154 read on the film by Claude Sonnet, 146 as the text. The other 8 are figures or the crop (4), erratum 2, and three misprints of 1742 the text corrects as the editors do (Life.39 "of | of", VIII.37 "there", IX.21 "you mother"; `provenance/PLAN.md`, step 2). No change to the text.
- P. 249: Tesseract read its leaf, which has no OCR; its first and last words are those at the page breaks of the XML. The break stands.
- The advertisement: read a second time on the film by Claude Opus; the same words. No change.

## 1.0 (2026-12-22)

First version. Built by `tools/transcription/mam_data.py`, `mam_edition.py`, `mam_gloss.py` and `tools/convert_aurelius.py`.

- Base: Glasgow 1742, the first edition of Hutcheson and Moor's translation, in James Moore and Michael Silverthorne's text as Liberty Fund prints it (2008), from the Online Library of Liberty XML (title 2133). Their introduction, notes and endnote calls are left out. The translators' notes are kept, marked as the editors mark them.
- Pages: the 1742 page numbers the XML marks, each linked to its leaf of the 1742 film on archive.org (311 pages, 259 page breaks).
- Errata: errata 1–3 are in the text, as the editors print them: two corrections and a note on IX.37 that 1742 prints only in the errata. The instruction of erratum 4, which the editors put into the note to X.8, is left out. The errata leaf is a unit.
- QC: the text against the OCR of the films of 1742, 1749 and 1752, word by word (`tools/transcription/mam_qc.py`). The places where the 1742 film reads otherwise were read on the page images. Two readings of the whole text for slips (Claude Sonnet, then Claude Opus), each proposal read on the 1742 page image. 32 corrections: 12 slips of the XML and 20 spellings of 1742 the XML modernizes. 5 spaces left where a note call stood after an opening quotation mark or before a question mark are dropped (`provenance/PLAN.md`).
- Units: the title page; the life of the emperor by paragraph; Books I–XII by the translators' articles (IV.12); the errata; Gataker's Maxims of the Stoics and Apology by paragraph; the printer's advertisement, read from the film. 552 units; 337 notes.
- Reuse (`tools/transcription/mam_reuse.py`): 26 candidates read; 1 kept: Cicero, *De officiis* 1.102, in the note to VII.24.
- Glosses: 15 English translations of the Latin and Greek in the notes (Claude Sonnet).
- No divergences and no English layer: the text is English.
