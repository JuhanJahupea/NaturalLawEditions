# Plan: Grotius, *De veritate religionis christianae*, Le Clerc's edition of 1724

Rank 22 of `docs/NLEC_PLAN.md`, series no. 33. Liberty Fund prints: Hugo Grotius, *The Truth of the Christian Religion, with Jean Le Clerc's Notes and Additions*, translated by John Clarke, ed. Maria Rosa Antognazza (Indianapolis: Liberty Fund, 2012). Its copy text is Clarke's translation of 1743, made from Le Clerc's Latin edition of 1724.

## Step 0: the base (2026-12-22)

Liberty Fund's contents (Project MUSE table of contents): Clarke's dedication; Le Clerc's two addresses to the reader; Grotius's dedication to Bignon; Clarke's preface; the contents; Books I–VI with Grotius's and Le Clerc's notes; Le Clerc's two books (*De eligenda inter dissentientes Christianos sententia*; *Contra indifferentiam religionum*); the testimonies on Grotius's affection for the Church of England.

Candidates:
- Paris 1640 (Sébastien Cramoisy), the last edition Grotius saw, the first with his annotations. Archive.org `bub_gb_N_rOpPIeLwUC` (Naples copy, 624 pages). It lacks Le Clerc's notes and books, which Liberty Fund prints.
- Le Clerc's third recension, *Editio adcuratior* (Hagae-Comitis: apud fratres Vaillant & Prevost, 1724). Archive.org `bub_gb_yT1XXJjh-24C` (Naples copy, Google scan, 420 scans). It holds every part Liberty Fund prints in Latin: Grotius's text and annotations, Le Clerc's notes (signed "Clericus"), his dedication and preface, his two books and the testimonies. Clarke translated it.
- Leipzig 1709 and 1726 (Gleditsch, with Cyprian's *Analecta*) and Le Clerc's earlier recensions (1709, 1718) are not the copy text.

Base: the edition of 1724. It is the text Liberty Fund translates, and it is complete for the scope. Grotius's own edition of 1640 is not transcribed; where a reading of Grotius is in doubt, it can be checked there.

- Scans: 5 title; 6 blank; 7–9 Le Clerc's dedication "Veritatis et virtutis amantibus"; 10–12 Le Clerc "Lectori"; 13 Grotius's dedication to Bignon (Paris, 27 August 1639); 14–18 the Analysis (contents); 21–342 Books I–VI (pp. 1–310; Book II from scan 112, III 172, IV 225, V 257, VI 317); 343 "Typographus lectori" (p. 311); 344–349 "Loca praetermissa" (long Greek quotations of the notes, pp. 312–317); 350–389 *De eligenda* (pp. 318–357); 390–407 *Contra indifferentiam* (pp. 358–375); 408–416 the testimonies (pp. 376–384). Scans 1–4, 19–20 and 417–420 are covers, blanks and Google leaves.
- The scan repeats a run: scans 212–223 repeat 198–209 (pp. 178–189), and 210–211 repeat 226–227. The transcription takes 198–209 and 224 on, and skips 210–223.
- Notes: numbered, keyed to the text by superior figures, set in two columns under the text, each opening with a lemma ending in "]". Le Clerc's notes end with "Clericus". Notes run on across pages.
- The copy's Analysis has a reader's underlining.
- English: Clarke's translation is not in the Online Library of Liberty bucket. The Christian Classics Ethereal Library has it in ThML (`https://ccel.org/ccel/g/grotius/truth.xml`), from the London printing of 1829 (William Baynes), with Le Clerc's two books and the testimonies. The English layer is taken from it. In the passages compared, the wording of 1829 is Clarke's of 1743; spelling and capitals are modernized. Liberty Fund's own text (1743) is not used.

## Pipeline

- Page images: `tools/transcription/fetch_pages.py bub_gb_yT1XXJjh-24C VER24 5 416` into `work/scans/img/VER24` (scaled to 1300 × 1560). The notes are too small to read there, the Greek above all: `tools/transcription/fetch_halves.py bub_gb_yT1XXJjh-24C VER24 5 209` and `224 416` cut the full-size images (about 1534 × 2500) into an upper and a lower part in `work/scans/img/VER24H`, which the transcription reads.
- OCR: the item has no hOCR. `work/scans/ocr/VER24_hocr_*` are built from its DjVu XML (420 pages) for `qc_shingle.py`. The OCR is poor ("H. Grptjvs pe; V^ri^").
- Transcription: Claude Sonnet by `tools/transcription/TRANSCRIBE_PROMPT_VER24.md`, a pilot, then batches of about 15 scans. QC against archive.org's OCR; a second reading by Claude Opus.
- Units: the front matter by piece; Books I–VI by section (I.1 …); the Loca praetermissa; Le Clerc's two books by section; the three testimonies. Notes stay with their unit; Le Clerc's are marked.

## Checklist

- [x] 0. Witness: base print, scans, page count, Liberty Fund's copy text
- [ ] 1. Transcription and second reader; QC report
- [ ] 2. Units, ids, title pages; English layer
- [ ] 3. Sources
- [ ] 4. Reuse passes; incoming links
- [ ] 5. Divergences
- [ ] 6. Glosses
- [ ] 7. Changelog, catalogue, checks, PR
