# Resume note: J19 (Grotius, De veritate: marks of doubt) and J20 (Thomasius, Institutiones: doubts, Ahnert, citations)

Updated 2026-12-28. J19 is done: grotius-de-veritate-1724 is 1.1 in the working tree (rounds 1 and 2; not committed). J20 28.2 is done without a text change: thomasius-institutiones-1688 stays 1.1. J20 28.6 and 28.7 are open.

## Files (tools; the editions' files are listed in the report)

- `tools/transcription/ver24_doubts.py` (J19): `prep` (round 1 crops and batches), `apply [--round 2] [--write]`, `glosses <old text.json> <date>`, `passes <old text.json>`, `prep2` (round 2).
- `tools/transcription/VER24_DOUBTS_PROMPT.md`, `tools/transcription/VER24_DOUBTS2_PROMPT.md` (J19 readers' prompts).
- `tools/transcription/tho_doubts.py` and `tools/transcription/THO88_DOUBTS_PROMPT.md` (J20, 28.2): `prep`, `apply [--write]`, `notes [--write]`, `layers <old text.json>`.
- `tools/transcription/tho1702_collate.py` (J20, 28.6).

## J19: done (version 1.1, rounds 1 and 2)

- Round 1: five Claude Opus readers on 113 places (`work/ver24_doubts/out/v01-v05.json`). Round 2: one Claude Opus reader on 26 places (`out/w01.json`).
- Applied by `ver24_doubts.py apply --write` and `apply --round 2 --write` (rules in the script: `HOLD`, `FIX`, `EXTRA`, `R2_APPLY`, `FIX2`, `EXTRA2`; ids written in `work/ver24_doubts/written.json`, so apply can be re-run safely). Logs: `applied.json`, `applied_r2.json`.
- Result: 36 of the 50 places of the marks settled; of 64 remark places, 44 changed, 17 confirmed, 2 now marked (d063, d076), 1 open (d051, "præcipuæ" on scan 16, æ or a). Seven readings outside the places. 16 marks of doubt remain in 16 places (list in `texts/grotius-de-veritate-1724/README.md`).
- Rebuilt after each round: export, `ver24_data.py`, converter, `en_align_ver.py`; `ver24_doubts.py glosses <old text.json> 2026-12-28 [--round 2]` (tables `GLOSS`, `GLOSS2`); `ver24_doubts.py passes <old text.json>`; converter again. Two reuse rows moved.
- Version 1.1 (2026-12-28): CHANGELOG, PLAN and the texts README cover both rounds.
- Open: d051; the 16 marks; many glosses are runs cut at the old marks (`jbp_gloss.py batches` on the new text would join them; only the joined runs need a new translation, Claude Sonnet).

## J20

### 28.2, the four marks of doubt (done; the marks stay)

The reader (Claude Opus, `work/tho_doubts/out.json`) found all four unsure: both 1688 copies show the same broken or faint sort. The marks stay; the text is unchanged, so the edition stays 1.1 (data.json hash b999b771... unchanged). `tho_doubts.py notes --write` added the outcome and the 1702 reading to each page's `notes_scan` (exported to `texts/thomasius-institutiones-1688/THO88.json`); the texts README names them. 1702 reads "adduceret" (p. 39), "declarandi" (p. 216), "Heres" (p. 341), "privigni" (p. 529).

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

J19: five Claude Opus agents (round 1, 113 places), one Claude Opus agent (round 2, 26 places). J20 28.2: one Claude Opus agent (4 places).
