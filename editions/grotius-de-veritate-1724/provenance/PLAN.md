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
- [x] 1. Transcription and second reader; QC report
- [x] 2. Units, ids, title pages; English layer
- [x] 3. Sources
- [x] 4. Reuse passes; incoming links
- [x] 5. Divergences
- [x] 6. Glosses
- [x] 7. Changelog, catalogue, checks, PR

## Steps 1–7 (2026-12-22)

- Transcription (`texts/grotius-de-veritate-1724/README.md`): 398 pages read by Claude Sonnet, all read again by Claude Opus (701 line corrections; the notes of 271 pages read again whole, most of them for the Greek). 53 marks of doubt remain.
- Lost pages: the Naples copy lacks pp. 242 and 260. Their text and notes come from the London reprint of 1755 (Nourse; archive.org hugogrotiusdeve00clergoog), which prints Le Clerc's preface of 1724 (`texts/grotius-de-veritate-1724/NOU55.json`). The page breaks there link to that copy.
- Notes: the print numbers them by opening (verso and recto) and may set a note on the page before its call. `tools/transcription/ver24_data.py` matches each note within its opening. All 920 notes find their calls.
- Units: 145 (Tit; Ded; Lect.1–2; Big; Anal; I.1–VI.11; III.Add, the addenda to the notes; Typ; Loca.1–8; El.1–13; In.1–5; Test.0–3).
- English layer: the 1829 printing of Clarke's translation from the Christian Classics Ethereal Library (`tools/transcription/en_align_ver.py`), aligned to 132 units.
- Sources and reuse (`tools/transcription/praedae_shared.py ver`, `praedae_merge.py ver`): 109 rows found against *De iure belli ac pacis*, *De jure praedae*, Cicero and Seneca; Claude Sonnet read every row; 49 kept (Grotius, *De iure belli ac pacis* 18, *De jure praedae* 4, Cicero 17, Seneca 10). The table against *De iure belli ac pacis* carries a `dating` header: its notes (1642) are later than the annotations to *De veritate* (1640). Step F found no rows: most mentions of Cicero and Seneca cite a place without quoting it.
- Incoming links: none. No text of the collection cites Grotius's *De veritate* (Culverwell's "De Veritate" is Herbert of Cherbury's).
- Divergences (`tools/transcription/praedae_div.py ver`): 56 pairs of a section of Books I–VI and a section of *De iure belli ac pacis* (reuse or vocabulary) screened by Claude Sonnet; none flagged at confidence 0.4 or more. No layer.

## Version 1.1: the marks of doubt (2026-12-28)

- Images: the Google scan's original PNGs (archive.org `bub_gb_yT1XXJjh-24C_images.tar`, member `gb_yT1XXJjh-24C_<scan, six digits>.png`, about 1541 × 2500), lossless and more legible than the JPEG halves. 77 pages in `work/ver24_doubts/png/`.
- Places (`tools/transcription/ver24_doubts.py prep`): the 50 places of the 53 marks of doubt; 57 readings the second readers left unsettled in their remarks (the italic æ against a of the notes, the abbreviated Greek articles, a few words they named); 6 italic words of the notes whose a-form is rare in the collection's Latin and whose æ-form is common. 113 places, 97 crops (notes enlarged twice, the text 1.3 times). A place in the notes is found by its share of the page's note letters over the note lines.
- Reading: five Claude Opus agents by `tools/transcription/VER24_DOUBTS_PROMPT.md` (91 read, 15 unsure, 2 unread, 5 not in the crop). Applied by `ver24_doubts.py apply --write`: only the answers marked "read"; three held for a second look (d004 and d012, read as misprints; d042, part of a compendium). Six readings outside the places that a reader saw on the crop and named are applied too (`EXTRA`).
- Result of round 1: 32 of the 50 places settled; 40 of the 63 remark places changed, 16 confirmed.
- Glosses (`ver24_doubts.py glosses <text.json before> 2026-12-28`, with `--round 2` the table `GLOSS2`): moved to the new text by the changes between the two texts; the passage, note or translation of the glosses on the places read set by hand in `GLOSS` and `GLOSS2`. Reuse rows (`ver24_doubts.py passes <text.json before>`, then the converter): two rows moved.
- Round 2 (`ver24_doubts.py prep2`, `VER24_DOUBTS2_PROMPT.md`): the 25 places round 1 left open and the second "Abrama" of scan 86 (26 items), on the crops of round 1 with three-times enlargements, or on the whole notes or text where round 1 did not find the place; one Claude Opus agent (9 read, 14 unsure, 3 unread). Applied by `apply --round 2 --write`: the answers marked "read"; ten unsure or unread answers that put the mark where the print has the doubt (`R2_APPLY`: a word read from the sense under a blot, "[?]φ" with no apostrophe printed, "I[?]I." for III); d022's stop (`FIX2`); "munere vitæ", seen on the crop of d059 (`EXTRA2`). Not applied: d051 (æ or a, scan 16).
- Result: 36 of the 50 places of the marks settled; of 64 remark places, 44 changed, 17 confirmed, 2 now marked, 1 open. 16 marks of doubt in 16 places remain.
- Later: many glosses are runs cut at the old marks. `jbp_gloss.py batches` on the new text would join them; only the joined runs need a new translation.

## Version 1.2: the changes against Paris 1640 (2026-12-30)

- Witness: Paris 1640 (Sébastien Cramoisy), the last edition Grotius saw, the first with his annotations. Naples copy, Google scan, archive.org `bub_gb_N_rOpPIeLwUC` (624 images): text leaves 18–232 (pp. 1–213), annotations 238–616 (pp. 219–581), the Addenda ad Annotata on leaves 614–616. The copy lacks Grotius's dedication to Bignon.
- Downloads (work/ver24_1640/): the item's djvu XML (`ia/`) and the page images at 2000 px (`img/`), from archive.org.
- Build order: `ver24_1640.py leaves` (the djvu text into leaves: text, annotations, margins, running heads; the leaves the scan repeats, 285–298 again as 299–313, counted once); `tess` (Tesseract on the kept leaves); `collate` (both OCRs against Books I–VI and Grotius's annotations, Le Clerc's notes and additions masked, the Addenda taken out of the notes before alignment); `round1` (jobs file `work/open_problems/readers/ver24_1640_round1.json`: 23 Claude Sonnet batches of Latin places, 1 Claude Sonnet batch of joined Greek runs, 2 Claude Opus batches of a Greek pilot); `qc` (round 1 read by script); `round2` (`ver24_1640_round2.json`: Claude Opus re-reads, a check of Claude Sonnet, a tenth of the Greek; 12 of its 18 jobs run); `items`; then `ver24_data.py`, `ver24_1640.py write`, `convert_grotius_de_veritate_1724.py`, `en_align_ver.py`.
- Prompts: `READ_1640_PROMPT_VER.md` (Latin places), `GREEK_1640_PROMPT_VER.md` (Greek), `CHECK_1640_PROMPT_VER.md` (the check), `GLOSS_PROMPT_VER.md` (the joined runs).
- Round 1: 552 places read by Claude Sonnet, 100 of them on crops cut at the left or ending before the place. The cause was the column bounds of 19 leaves, which the gutter at the image edge pushed out; `leaves` now finds the left edge from the densest run of line starts.
- Round 2: 90 places on new crops, 40 checks and 55 Greek places (53 sampled, 2 re-crops), all Claude Opus. The cost was over twice the plan, so six check batches (c02–c07) were dropped: the check covers 40 text places only.
- Result: 285 items (207 changed, 23 added, 25 dropped, 15 moved, 15 marks of doubt). Error measured: 40 of 40 checked readings right in their words. Greek sample: 22 of 53 places with a word-level difference. Not compared: 476 Greek places, the Addenda's wording, 2,024 noise places, 1,208 places neither OCR reads.
- Cost: round 1 $4.68 (Claude Sonnet $3.57, Claude Opus $1.11); round 2 $5.29 (Claude Opus). Plan $3.5.
- Glosses: the 23 joined runs replace 58 glosses (`ver24_1640.py write`, as `jbp_gloss.py merge`).
