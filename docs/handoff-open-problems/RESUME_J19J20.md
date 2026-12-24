# Resume note: J19 (Grotius, De veritate: marks of doubt) and J20 (Thomasius, Institutiones: doubts, Ahnert, citations)

Stopped on 2026-12-24 at the coordinator's request, before any reader round. No edition data was changed: both editions stand at their committed versions (grotius-de-veritate-1724 1.0; thomasius-institutiones-1688 1.1). The next version steps are 1.1 and 1.2.

## Files added (tools; nothing in editions/ or docs/ changed)

- `tools/transcription/ver24_doubts.py` (J19): `prep` makes the crops, batches and jobs file; `apply [--write]` puts the readers' answers into `work/tr/VER24/`.
- `tools/transcription/VER24_DOUBTS_PROMPT.md` (J19): the readers' prompt.
- `tools/transcription/tho1702_collate.py` (J20, item 28.6): places the 1688 units and the 245 translation flags on the OCR of the Halle 1702 printing.

## J19: ready for readers

Done:
- The 53 marks of doubt are 50 places (three words hold two marks each). Listed by `MARK` in `ver24_doubts.py`.
- The second readers' remarks (`work/tr/VER24_check/`) were read. 57 places they left unsettled are listed in `REMARKS`: the italic æ against a of the notes, the abbreviated Greek articles, and a few words they asked to be checked (106 "Bræiverat", 101 "hamanæ", 227 "κατὰ ψυχὴν" and others). A screen of the italic note words whose a-form is rare and whose æ-form is common in the collection's Latin adds 6 (51, 105, 123, 191, 200, 311). 113 items on 77 pages.
- Page images: the Google scan's original lossless PNGs (archive.org `bub_gb_yT1XXJjh-24C_images.tar`, member `gb_yT1XXJjh-24C_<scan, 6 digits>.png`, 1541 x 2500), 77 pages in `work/ver24_doubts/png/`. They read far better than the JPEGs of `work/scans/img/VER24H/` (tested on scans 25 and 266).
- 97 crops in `work/ver24_doubts/crops/` (notes enlarged twice, body 1.3 times; places of one page share a crop where they overlap). Each place is found by its body line, or by its share of the page's note letters spread over the lines of the two note columns. Spot checks (scans 63, 135, 201, 255) hold the place.
- The rebuild is reproducible: `python3 tools/transcription/ver24_data.py work/ver24/ver24_data.json` gives the SHA-256 of `editions/grotius-de-veritate-1724/provenance/README.md` (35ba81f6...).

Jobs file: `work/ver24_doubts/jobs.txt`. 5 agents, Claude Opus (Read and Write only). Batches v01-v05: 25, 26, 24, 19 and 19 items; 20, 20, 20, 18 and 19 crops. Outputs: `work/ver24_doubts/out/v0N.json`.

Next, when the outputs are in:
1. `python3 -I tools/transcription/ver24_doubts.py apply` (dry run: lists each change; "unread" and "not in crop" leave the file as it is). Re-crop any "not in crop" item by hand (widen its box in `work/ver24_doubts/items.json`) and read it again.
2. `python3 -I tools/transcription/ver24_doubts.py apply --write`
3. `python3 tools/transcription/export_tr.py grotius-de-veritate-1724 VER24`
4. `python3 tools/transcription/ver24_data.py work/ver24/ver24_data.json`
5. `python3 tools/convert_grotius_de_veritate_1724.py work/ver24/ver24_data.json`, then `python3 tools/transcription/en_align_ver.py` (the layer has no flags, so a rebuild loses nothing).
6. Offsets: the changes alter letters in the notes. Check that every gloss of `layers/glosses.json` still quotes its `at` (the glosses were placed by `tools/transcription/jbp_gloss.py merge work/ver_gloss <date> --ed grotius-de-veritate-1724` from the runs of `work/ver_gloss/in/`; the runs' offsets are those of version 1.0, so a re-placement by the gloss's `text` is needed where a run changed) and that the reuse passes still quote the text (`node tools/check_edition.js grotius-de-veritate-1724 work/ver24/ver24_data.json http://localhost:8000/`).
7. Version 1.1 in `edition.json` (`changed` 2026-12-24 or the day of the work), a CHANGELOG entry, `provenance/PLAN.md` and `texts/grotius-de-veritate-1724/README.md` (the count of marks left; the method), then `node tools/check_links.js http://localhost:8000/`.
8. OPEN_PROBLEMS 24.4: the marks left and the remark places read, with counts.

## J20: started; no reader round prepared yet

### 28.2, the four marks of doubt (scans 49, 348, 542, 789)

Units and the 1702 leaves (archive.org `11224615bsb`, image n = leaf):
- scan 49, Diss.40, body line 3, "addu[?]eret": 1702 leaf 42 (the OCR has "eamquein re tipfius Auguftini verba").
- scan 348, II.6.27, line 3, "declarand[?] voluntatem": 1702 leaf 303 (§ 27 starts at the foot of leaf 302).
- scan 542, II.11.39, line 28, "H[?]res meus": 1702 leaf 427 or 428.
- scan 789, III.3.218, line 2, "privign[i]": 1702 leaf 618 (the OCR has "mennon.evidens,fed valdedubium eft ... privigni").
- The check copy (THO88J) pages from `work/tho/jmap.json`: 49 → J1 47, 348 → J2 100, 542 → J2 294, 789 → J3 209 (`work/scans/img/THO88J<n>/p<NNNN>.jpg`); the base pages are `work/scans/img/THO88/p<NNNN>.jpg` (1300 px wide).
- To do: fetch the 1702 pages (`https://archive.org/download/11224615bsb/page/n<leaf>.jpg`, 2039 x 2375; legible at half size), crop the three images of each place, one small Claude Opus agent. Apply in `work/tr/THO88/` (the page files), then `python3 tools/transcription/export_tr.py thomasius-institutiones-1688 THO88`, `python3 tools/transcription/tho88_data.py work/tho/tho88_data.json`, `python3 tools/convert_thomasius_institutiones_1688.py work/tho/tho88_data.json`. The English layer must not be rebuilt with `en_align_tho.py` (it would drop the second reading of the flags): the four places are words in the main text, so check that the layer's `fr` spans still fit, and shift them by script if a reading changes a word's length.

### 28.6, Ahnert and the later editions

Found without readers:
- Ahnert's own notes name two more places where he translates text added in later editions: Book II note 124 (at II.11.86, the sentence "If we are discussing the means of removing any kind of obscurity, we need to retain the meaning ... closest to the reason for the law"; "This sentence was added in later editions (see German edition, Halle, 1709)") and Book II note 136 (at II.11.148, the sentence "But if one of the latter ceases ... as long as the principal reason is still valid"; "This sentence is not in the first edition of the Institutes but was added later"). Source: `work/en_tho/oll_paste.txt`, lines 9696-9719 and 10028-10035. Neither unit has a flag. The layer's `source` names only I.1.75 (note 10). These two should be added to the `source` text of `layers/english.json` and to the same sentence in `tools/transcription/en_align_tho.py`.
- His other notes on later editions (I.1.3-5 and 11-20 modified, I.2.127-130 removed, I.3.53 reworded, II.1.165-173, paragraphs 102 and 103 reversed (his note 70), a paragraph shortened (note 129)) say what the later editions changed, not that he follows them.

The 1702 OCR (`work/tho1702/ocr/`: djvu.txt, hOCR search text and page index, page numbers, scandata, the full hOCR) is poor: Tesseract with the German model, 8-gram hit rate 0.3-0.6 a leaf, much worse in Book II. `python3 -I tools/transcription/tho1702_collate.py` writes `work/tho1702/collate.json`:
- all 2,923 units placed on the 1702 leaves (a chain of 2,140 anchor units);
- of 245 flags, 153 stand where the OCR is readable (context coverage ≥ 0.5); at 134 of these the flag's Latin is in the 1702 OCR too (coverage ≥ 0.5), so 1702 reads as 1688 there; 19 differ, most of them OCR failures; 79 stand where the OCR is unreadable; 13 are not placed.
- Proposed reading (not prepared): the flags that could come from a different Latin (mistranslation, addition, omission, and shift of severity 2 or more) where the OCR does not confirm 1688: 54 flags (mistranslation 36, addition 8, omission 6, shift 4), on 68 leaves of 1702, plus the three controls (I.1.75, II.11.86, II.11.148). 42 of the 54 have one leaf; 12 have 2-5 (Diss.52 and Diss.54 on leaves 63-67; II.8.96 on 354-358; Ded3 on 450-454, perhaps not in 1702 at all). Crops: the leaf's text block at about 1100 px wide, or the half of it that holds the place (map the OCR offset to a line through the hOCR word boxes; a parser for `11224615bsb_hocr.html` was being written when the work stopped). About 4 Claude Opus agents.
- Result to apply: a sentence added to the note of each flag where Ahnert follows the later text (the verdicts of the second reading kept), and the places named in the layer's `source`.

### 28.7, citation rows

Not started. `work/tho/reuse/gold.json` holds the 94 mentions (Grotius 59, Pufendorf 28, Cicero 7); 79 Grotius and Pufendorf mentions have no row (52 Grotius, 27 Pufendorf; one, Diss.41, cites DJNG I.5 by place). Many mentions in the Dissertatio are about the controversy and name no place. Plan: a script gives each mention its context and candidate units of `grotius-de-jure-belli-1646`, `pufendorf-de-jure-naturae-1688` (the Latin DJNG, version 1.2), `pufendorf-de-officio-1673` and `pufendorf-elementorum-1672` by shared vocabulary; Claude Sonnet writes a citation row or "no row". Rows on the existing tables go to `editions/thomasius-institutiones-1688/passes/additions.json` (`tools/nle.py write_tables`); rows on the Latin DJNG need a new table: add the text to `TEXTS` in `tools/convert_thomasius_institutiones_1688.py` and write a pass `passes/pufendorf-de-jure-naturae-1688.json` (header with steps and description), ids above every id of the edition (the passes use 1000-7xxx).

## Reader cost so far

None. Downloads only (archive.org).
