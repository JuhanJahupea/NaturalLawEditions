# Plan: Thomasius, *Institutiones jurisprudentiae divinae* (Frankfurt and Leipzig 1688)

Rank 11 of `docs/NLEC_PLAN.md`, series no. 32. Edition id `thomasius-institutiones-1688`. Siglum of the transcription: THO88.

## Step 0: the base

Choice: the first edition, *Christiani Thomasii Institutiones jurisprudentiae divinae, in positiones succinctè contractae, in quibus hypotheses illustris Pufendorffii circa doctrinam juris naturalis apodicticè demonstrantur & corroborantur, praecepta vero juris divini positivi universalis primùm à jure naturali distinctè secernuntur, & perspicuè explicantur. His praemissa est Dissertatio prooemialis & magnam partem apologetica* (Frankfurt and Leipzig: Moritz Georg Weidmann, 1688), octavo. The plan's "Leipzig 1688" is corrected: the imprint reads "Francofurti & Lipsiae".

Editions: 1688 (the first; Liber I appeared first, Libri II and III followed, each with its own title page and dedication), Halle 1694, 1702, 1710, 1717, 1720 in Thomasius's lifetime, and 1730 (the seventh, posthumous, "Institutionum jurisprudentiae divinae libri tres", reprinted by Scientia, Aalen, 1963 and 1994). From 1694 the text carries Thomasius's revisions (Ahnert's notes name some: I.1.3–5 and 11–20 expanded, I.2.127–130 removed, the end of I.3.53 changed, II.1.165–173 removed).

Options:

1. 1688. Chosen. It is the text of the controversy with Alberti that the dissertation answers, and the text Ahnert translates (Liberty Fund 2011: "The translation of the Institutes is based on the 1688 Leipzig Latin edition", checked against 1730 and the German of 1709). The English then aligns with the Latin.
2. 1730, the seventh edition, posthumous (Thomasius died in 1728). Not chosen as base: the English follows 1688, and the later changes are given as the 1730 layer (1.4). Scans for a later collation: MDZ `bsb10008031` (1730), `bsb11068047` (1694), `bsb10008030` (1702).

## Witness

- Base copy: Bayerische Staatsbibliothek, Ph.u. 503#Beibd.2, MDZ [bsb10047156](https://www.digitale-sammlungen.de/en/view/bsb10047156?page=1), 982 scans, colour; complete and in order. Scans: 1 title; 3–4 dedication to Johann Friedrich von Rhez; 5–98 "Dissertatio prooemialis ad auditores" (pp. 1–94; the last § lists misprints); 99–248 Liber I (pp. 3–152); 249 title of Liber II (motto: Lactantius); 251–252 dedication of Liber II to Johann Friedrich Bachoff von Echt; 253–596 Liber II (pp. 1–344); 597 title of Liber III (motto: Lactantius, *De origine erroris* c. 5); 599–600 dedication to August Heiland; 601–980 Liber III (380 pages, printed 1–378: two numbers repeat). Left out: blank versos (2, 250, 598), scans 981–982.
- Check copy: Bayerische Staatsbibliothek, 999/Jur.202(1/3), three volumes, MDZ `bsb11100262` (246 scans: dedication, Dissertatio, Liber I), `bsb11100263` (350: dedication, Liber II), `bsb11100264` (418: title, dedication, Liber III). Cleaner paper, but the first volume lacks the general title and Dissertatio pp. 90–91, Liber I p. 151 is a folded scan, the second volume lacks the title of Liber II, and the third repeats runs of scans (canvases 184–199, 372–375, 388–393 and others). Used for its OCR (MDZ) in the QC. Siglum THO88J.
- MDZ OCR of both copies: `tools/transcription/mdz_ocr.py`; images: `tools/transcription/mdz_img.py` (width 1300).

## English

- Liberty Fund 2011: *Institutes of Divine Jurisprudence, with Selections from Foundations of the Law of Nature and Nations*, edited and translated by Thomas Ahnert. The text of the print PDF (`Thomasius_1590_LFeBk.pdf`) was supplied in chat on 2026-12-15 and saved as `work/en_tho/oll_paste.txt`; OLL refuses automated requests.
- `tools/transcription/en_extract_tho.py`: 2,918 units (Dissertatio 54 §§; Liber I 536, II 1,184, III 1,142; the mottoes of Books II and III, with the dedication to Heiland). Ahnert's 447 notes (numbered per book) are separated out; they and his introduction, note on the text and acknowledgments stay out of the layers. The selections from the *Fundamenta* (1705) are a different work and are left out.
- Ahnert leaves out the misprint list (Dissertatio § 55) and the dedications to von Rhez and Bachoff; he prints the Heiland dedication. He follows later editions at I.1.75 (his note 10).

## Sources the collection holds

- Pufendorf: *Elementorum* 1672 (ELE72), *De officio* 1673 (OFF73), *De jure naturae et gentium* in Latin, Amsterdam 1688, which reprints Frankfurt 1684 (DJN88, `pufendorf-de-jure-naturae-1688`, with its 1684 changes layer; compared in version 1.2), and in Barbeyrac's French (PUF34). Thomasius defends Pufendorf's hypotheses and follows *De officio*'s order in Books II–III (Dissertatio § 24); he says whole points are taken from Pufendorf "without a word changed" (§ 25).
- Grotius, *De jure belli ac pacis* 1646 (JBP46), with Barbeyrac's French (GRO24).
- Cicero, Seneca (the Latin Library texts).
- Not in the collection: Alberti, Osiander, Uffelmann, Velthuysen, Seckendorff, Jacob Thomasius. The Digest: Book I only.

## Checklist

- [x] 0. Witness: 1688, BSB Ph.u. 503 copy; check copy BSB 999/Jur.202 (three volumes).
- [x] 1. Transcription (Claude Sonnet, `lean-reader`, `TRANSCRIBE_PROMPT_THO88.md`): 977 scans in 81 batches. QC against the OCR of both copies; second reading of every page (Claude Opus, `CHECK_PROMPT_THO88.md`, 82 batches, 2,500 corrections). `texts/thomasius-institutiones-1688/`.
- [x] 2. Units: title, dedications, Dissertatio by §, Libri I–III by chapter and §, the mottoes: 2,923 units. English layer aligned (2,919 units).
- [x] 3. Sources. Thomasius names Grotius (59 mentions), Pufendorf (28) and Cicero (7) (`work/tho/reuse/gold.json`). Alberti, Osiander, Velthuysen and Hobbes are not in the collection. Of the Digest the collection holds Book I only (`digest-latin-library`); it was not compared.
- [x] 4. Reuse, Latin against Latin (`tools/transcription/tho_shared.py`, `tho_merge.py`, `tho_segments.py`): *De officio* 1673, *Elementorum* 1672, Grotius 1646, Cicero, Seneca. 443 candidates; Claude Sonnet read all of them (`LEAN_CHECK_PROMPT_THO.md`) and dropped 50. *De officio* 265 rows (261 match, 4 possible); Grotius 77 (69, 8); *Elementorum* 40 (30, 10); Cicero 9 (8, 1); Seneca 2 (1, 1). The tables cover 7 of the 59 Grotius mentions and 1 of the 28 Pufendorf mentions.
- [x] 4b. Reuse against *De jure naturae et gentium*, Latin of 1688 (version 1.2, 2026-12-29; below): 479 rows in 365 §§ (S 469, C 10).
- [x] 5. Divergences from *De officio* and Grotius (`tools/transcription/tho_div.py`): 552 pairs on 305 sections screened by Claude Sonnet (the 120 sections nearest *De officio* and Grotius by vocabulary and the sections with reuse rows); 55 flagged; Claude Opus kept 47 (Grotius 27, *De officio* 20).
- [x] 6. Incoming links. None: no table of the collection has the *Institutiones* as its source.
- [x] 7. Glosses (60 Greek passages); translation flags (281 in 266 units); catalogue; checks (`node tools/check_edition.js`, `node tools/check_links.js`); changelog.
- [x] Cost: agent calls and tokens per step (below). 113.4M agent tokens with cache reads, $160.35.

## Costs

| Step | Agents | Model | Cost |
|---|---|---|---|
| 1. Transcription pilot | 1 | Sonnet | $0.33 |
| 1. Transcription (81 batches) | 81 | Sonnet | $30.54 |
| 1. Second reading (82 batches) | 82 | Opus | $117.72 |
| 4. Reuse check (18 batches) | 9 | Sonnet | $1.75 |
| 5. Divergence screen (39 batches) | 10 | Sonnet | $2.01 |
| 5. Divergence verify (7 batches) | 3 | Opus | $3.07 |
| 7. Glosses | 1 | Sonnet | $0.08 |
| 7. Translation flags (79 batches) | 16 | Sonnet | $4.84 |
| Total | 203 | | $160.35 |

Not in the table: the reuse readers of version 1.2 (22 agents: Claude Sonnet 16, Claude Opus 6). The coordinator ran them; their cost is not recorded here.

## Second reading of the translation flags (2026-12-24)

- The flags were read twice, first by Claude Sonnet, then by Claude Opus: 281 flags read, 192 kept, 53 revised, 36 dropped (`tools/transcription/flags_second.py`, `tools/transcription/FLAGS_SECOND_PROMPT.md`; every verdict in `work/flags2/thomasius-institutiones-1688/summary.json`, which git does not track).
- The second reading stands in `layers/english.json` only. `tools/transcription/en_align_tho.py` rebuilds the layer and its description: it keeps the flags of a unit whose alignment does not change but writes its own description, without the sentence on the second reading. A rebuild would undo the second reading.

## Reuse against *De jure naturae et gentium* (2026-12-29, version 1.2)

- Source: the collection's Latin of Amsterdam 1688 (`pufendorf-de-jure-naturae-1688`, version 1.3), which reprints Frankfurt 1684. The table is new; *De jure naturae* was not in the collection in Latin when 1.0 was built.
- Step S: `python3 tools/transcription/tho_shared.py work/tho_djn/reuse --src DJN`. The segments are Cicero, Seneca and DJN (`tho_segments.py`). A DJN row gives way to a classical row on the same words (9 rows). *De officio* is not among the segments: it abridges *De jure naturae*, and a passage that matches both has a row in each table. 526 candidates in 405 §§.
- Check: `python3 tools/transcription/tho_merge.py work/tho_djn/reuse check work/tho_djn/check --src DJN`. One passage that is only a citation was dropped by script. Claude Sonnet read the other 525 (k000-k014, `LEAN_CHECK_PROMPT_THO_DJN.md`). Claude Opus read the 203 rows of fewer than eight matched words on its own (o000-o005, the same prompt); its verdict decides them (review step K2). The readings agree on 189 of the 203: Claude Sonnet weak and Claude Opus keep 7, keep and weak 4, drop and weak 2, weak and drop 1.
- Write: `tho_merge.py work/tho_djn/reuse write work/tho_djn/check 2026-12-29 --src DJN --write` (ids 9000+). Keep 432, weak 37 (possible), drop 56: 469 rows in 355 §§.
- Step C: `python3 tools/transcription/tho_cite.py batches work/tho_djn/cite`, then `write work/tho_djn/cite 2026-12-29 --write` (ids 9500+, after the S rows). The script finds 3 mentions of the work. Only Diss. § 41 names a place, DJN I.5, for the canons of I.1 §§ 66-77. The citing § and the 12 §§ were read against the whole chapter (Claude Sonnet, `LEAN_CITE_PROMPT_THO.md`): 10 rows, 2 none (I.1.72, I.1.75), 1 covered by an S row (I.1.74).
- Rows on the 1684 additions: 8 stand on an addition, 2 more touch one. They are counted, not marked: Thomasius wrote after 1684.
- Converter: DJN88 in TEXTS. `tools/link_editions.py --to pufendorf-de-jure-naturae-1688` changed no table of another edition. It set the toUnit of 4 short rows to another § by the 5-letter share (the rows have no page id). The converter, run last, puts back the pass's toUnit; the table has no toScore.
- Not done: divergences against DJN. A screen would need a `--djn` mode in `tho_div.py`, like `hei_div.py --djn`. It would take the DJN §§ of the pass rows and the §§ nearest by vocabulary, and cut each DJN § around the matched passage: 458 DJN §§ are longer than the 3,000-character cut. It would also need a rule for the 20 *De officio* divergences, 10 of whose §§ have DJN rows. Estimate: 400-550 pairs, 35-45 screen batches (Claude Sonnet, about $2-4), 50-80 flagged pairs in 7-10 verify batches (Claude Opus, about $4-6).

## Ahnert and the 1730 Latin (2026-12-30, version 1.3)

- Collation of 1730 (both archive.org copies, ABBYY OCR) with 1688: `python3 -I tools/transcription/tho_changes.py collate` (work/tho_changes/collate.json; downloads in work/tho1694/, work/tho1730a/, work/tho1730b/).
- Flags: `python3 -I tools/transcription/tho_ahnert.py prep` (18 items, Claude Opus, `THO_AHNERT_PROMPT.md`), then `apply --write`: it adds the reader's sentence to each flag where Ahnert follows 1730 (sure), and the notes 124 and 136 to the layer's `source`. It edits `layers/english.json` in place and can be run again. Do not run `en_align_tho.py`.
- Round 2: `tho_ahnert.py prep2` (the two doubtful flags, I.1.16 and II.1.148, on whole 1730 pages).
- Build order (1.3; replaced by the order below).

## The 1730 changes, DJN divergences and citations by name (2026-12-30, version 1.4)

- Changes layer: `python3 -I tools/transcription/tho_changes.py collate`; `prep` (round 1, 805 places, 33 batches, Claude Sonnet, `THO_CHANGES_READ_PROMPT.md`); `prep2` (round 2: k00-k10 Claude Opus check, `THO_CHANGES_CHECK_PROMPT.md`; d00-d33 Claude Sonnet dating and new readings, `THO_CHANGES_DATE_PROMPT.md`); `layer 2026-12-30 --write` (writes `layers/changes-1730.json` and the marks in work/tho/tho88_data.json). The converter reads the marks back and asserts they match the layer. Readings and crops: work/tho_changes/read1/, read2/ (git does not track work/).
- DJN divergences: `tho_div.py screen work/tho_div_djn/screen --djn`, `verify work/tho_div_djn/screen work/tho_div_djn/verify --djn`, `write work/tho_div_djn/verify 2026-12-30 --djn --write` (passes/divergences-pufendorf-de-jure-naturae-1688.json). Prompts `LEAN_DIV_SCREEN_PROMPT_THO_DJN.md`, `LEAN_DIV_VERIFY_PROMPT_THO_DJN.md`.
- Citations by name: `tho_mentions.py prep` (Claude Sonnet, `THO_MENTIONS_PROMPT.md`), `prep2` (Claude Opus, `THO_MENTIONS_CHECK_PROMPT.md`), `write 2026-12-30 --write` (passes/additions.json, step M, ids 9800+).
- Translation flags: `tho_ahnert.py apply --write` reads round 1 (work/tho_ahnert/out) and round 2 (out2).
- Build order for this edition: `export_tr.py`, `tho88_data.py work/tho/tho88_data.json`, `tho_changes.py layer <date> --write`, `convert_thomasius_institutiones_1688.py work/tho/tho88_data.json`, `tho_ahnert.py apply --write`. Do not run `en_align_tho.py`. `tho88_data.py` rewrites data.json without the marks, so `tho_changes.py layer` must follow it.
