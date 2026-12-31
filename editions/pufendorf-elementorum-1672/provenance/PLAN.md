# Plan: Pufendorf, *Elementorum jurisprudentiae universalis libri II* (Cambridge 1672)

Rank 10 of `docs/NLEC_PLAN.md`, series no. 31. Edition id `pufendorf-elementorum-1672`. Text id and siglum of the transcription: `pufendorf-elementorum-1672`, ELE72.

## Step 0: the base

Choice: Cambridge 1672 ("Unà cum appendice De sphaera morali, & indicibus. Editio novissima & emendatissima"; Cantabrigiae, ex officina Joann. Hayes, Celeberrimae Academiae Typographi, impensis Joann. Creed, Bibliopolae Cantab.), octavo.

Seven Latin editions appeared in Pufendorf's lifetime: The Hague 1660, Jena 1660, Zwickau 1668, Jena 1669, Cambridge 1672, Frankfurt and Jena 1680, Frankfurt 1694 (Liberty Fund's description of Behme's edition).

Options:

1. The Hague 1660 (Adriaan Vlacq), the first edition. Not chosen. It lacks the appendix on the moral sphere and the indexes. Scan: MDZ `bsb10565726` (BSB J.rom.c. 237#Beibd.1, 396 images). Kept as the copy for a later collation.
2. Jena 1669, "denuo ad exemplar Hagae-Comitense impressi, appendice De sphaera morali aucti, indicibusque locupletati". Not chosen: Cambridge 1672 reprints it with the same additions, and the Getty copy (archive.org `samuelispufendor00pufe_0`, 586 images) has tight margins.
3. Cambridge 1672. Chosen. The text with the appendix and the indexes. The Carnegie *Classics of International Law* (1931) reproduced it in facsimile with Wehberg's introduction, and Oldfather's English translates it. Liberty Fund's edition (Behme, 2009) prints Oldfather's English. It is the text modern scholarship cites.

Who wrote the appendix on the moral sphere is not settled here. The preface names Erhard Weigel, professor of mathematics at Jena, as Pufendorf's friend.

## Witness

- Copy: University of California, Berkeley (Robbins Collection), archive.org [samuelispufendor00pufe](https://archive.org/details/samuelispufendor00pufe), 402 PDF pages, colour, clear type. The archive.org OCR (410 images) includes two duplicate leaves the PDF leaves out; scan numbers here are PDF pages.
- Scans: 5 title; 7–10 dedication to Karl Ludwig, Elector Palatine; 11–16 preface "Praefatio"; 17–20 "Index definitionum, axiomatum et observationum"; 21 Liber I (p. 1) to 262 (p. 242); 263 Liber II (p. 243) to 370 (p. 350); 371–396 "Index rerum".
- Book I: Definitions I–XXI, each with a two-column summary of its §§. Definition XVIII (pp. 210–226) holds the moral sphere, with a woodcut on p. 212 (scan 232). The "Appendix ad Def. XVIII. in qua explicatur Sphaera moralis" follows it (pp. 226–229, scans 246–249), without §§.
- Book II: Axioms I–II and Observations I–V, each with a summary and §§.
- Left out: the "Index rerum" (scans 371–396), blank leaves and endpapers.
- Check copy: the British Library copy of Cambridge 1672 on microfilm (Early English Books), archive.org [bim_early-english-books-1641-1700_elementorum-jurisprudent_pufendorf-samuel_1672](https://archive.org/details/bim_early-english-books-1641-1700_elementorum-jurisprudent_pufendorf-samuel_1672), 395 images, siglum ELE72E. Used for its OCR in the QC.

## English

- Liberty Fund 2009: *Two Books of the Elements of Universal Jurisprudence*, Oldfather's English (1931), edited by Thomas Behme. It translates the 1672 text. Behme checked it against the Latin of 1672 and made the terms consistent (potestas "authority", imperium "sovereignty"), with the Latin in brackets where he departs from them. The text of the OLL PDF (title 2220, `Pufendorf_1495_EBk_v6.0.pdf`, generated September 2011) was supplied in chat on 2026-12-15 and saved as `work/en_ele/oll_paste.txt`; OLL refuses automated requests (HTTP 403).
- The editor's introduction, note on the text and notes stay out of the layers, as do the few notes of Oldfather's that Behme keeps.
- The English §§ agree with the Latin §§ in number throughout (338 §§, 28 statements and summaries, the dedication, the preface and the appendix).

## Sources the collection holds

- Grotius, *De jure belli ac pacis* 1646 (JBP46) and Barbeyrac's French (GRO24). Pufendorf names Grotius in the preface and often in the text.
- Cicero, Seneca, the Digest (the Latin Library texts).
- Later works by Pufendorf: *De officio* 1673 (OFF73) and *De jure naturae et gentium* in Barbeyrac's French (PUF34). Both are later than the *Elementorum*: a table against them shows where Pufendorf reuses the *Elementorum*, not a source of it.
- Not in the collection: Hobbes, *De cive* and *Leviathan*; Weigel; Aristotle.

## Checklist

- [x] 0. Witness: Cambridge 1672, Berkeley copy; check copy the EEBO microfilm of Cambridge 1672.
- [x] 1. Transcription (Claude Sonnet, `lean-reader`): ELE72 scans 5, 7–370. QC against the OCR of both copies; second reading (Claude Opus) of every page. `texts/pufendorf-elementorum-1672/` (README there).
- [x] 2. Units: dedication, preface by page (the print sets the preface as one paragraph: Claude Opus checked the six page images on 2026-12-30, `tools/transcription/PRAEF_PARA_PROMPT_ELE.md`; the page breaks are the only division the print gives), Definitions I–XXI by §, the appendix, Axioms I–II and Observations I–V by §; the index of definitions left out (it repeats the statements). Edition 1.0, 353 units.
- [x] 3. Sources. Pufendorf names few: Grotius once, in the preface (Praef.5: much of the book is taken "ex mirando illo opere de Jure belli & pacis Viri Incomparabilis Hugonis Grotii"); Hobbes's *De cive* in the same place; Aristotle twice (Praef.2); Seneca once (Def.13.18); Weigel's disputation *De duratione* (Leipzig 1652) in the appendix. Gold set: 2 mentions of texts the collection holds (Grotius, Seneca); the Seneca line is found, the Grotius mention names the whole work.
- [x] 4. Reuse: against JBP46, Cicero, Seneca; OFF73 as a later text (`tools/transcription/ele_shared.py`, `ele_merge.py`). The collection holds no Digest. 233 candidates of shared wording; Claude Sonnet read 213 again (`LEAN_CHECK_PROMPT_ELE.md`) and dropped 39. Grotius 98 rows (95 match, 3 possible) in 36 units; *De officio* 95 (dated a later text in `tools/source_dating.py`); Seneca 1; the 6 Cicero candidates were stock phrases.
- [x] 5. Divergences: Grotius. 74 pairs on 53 §§ screened by Claude Sonnet; 20 flagged; Claude Opus kept 15 (`tools/transcription/ele_div.py`). Extended to every unit in 1.4 (2026-12-31): each unit against its closest Grotius section by vocabulary, 299 pairs screened by Claude Sonnet, 34 verified by Claude Opus (the 23 flagged and the 11 low-confidence `follows`), 19 kept; 34 items in all.
- [x] 6. Incoming links. None: no table of the collection has the *Elementorum* as its source.
- [x] 7. Build 1.1; glosses (11); catalogue; checks (`node tools/check_links.js`); changelog. English layer and translation flags in 1.2 (2026-12-15): `tools/transcription/en_extract_ele.py`, `en_align_ele.py`, `en_flags.py` with `TRANSLATE_CHECK_PROMPT_ELE.md`.
- [x] Cost: agent calls and tokens per step (below). Budget about $50; spent $45.93.

## Step 1: the transcription

- 365 pages, about 105,000 words. A Sonnet pilot (scans 21–32) and 30 batches of about 12 scans.
- The first readers' slips: the catchword copied into the body (255 pages), a space before a comma (363), modern spelling, round s for long s, stray markers. `tools/transcription/fix_ele72.py` deletes the first two; the second reading caught the rest.
- Second reading of every page by Claude Opus (`CHECK_PROMPT_ELE72.md`): 575 corrections. The OCR check alone was not enough: the OCR of both copies is poor (3.7% of words in neither), so it could not single out the worst pages.
- 13 marks of doubt, all type that did not ink: supplied from the sense in braces, read on the image; the British Library copy has the same gaps.
- Two misprinted § numbers in Observation IV (§ 14 as "4", § 35 as "39"); the markers follow the sequence.

## Costs

| Step | Agents | Model | Cost |
|---|---|---|---|
| 1. Transcription (pilot and 30 batches) | 31 | Sonnet | $11.09 |
| 1. Second reading (pilot and 30 batches) | 31 | Opus | $28.52 |
| 4. Reuse check (9 batches) | 3 | Sonnet | $1.03 |
| 5. Divergence screen (6 batches) | 2 | Sonnet | $0.60 |
| 5. Divergence verify (3 batches) | 1 | Opus | $1.78 |
| 7. Glosses | 1 | Sonnet | $0.04 |
| 7. Translation flags (24 batches) | 8 | Sonnet | $2.87 |
| Total | 77 | | $45.93 |

Version 1.4 (J34, 2026-12-30 and 31), costs estimated from the batch sizes at the rates of the first divergence round, not measured:

| Step | Agents | Model | Cost |
|---|---|---|---|
| Preface paragraphs (6 page images) | 1 | Opus | ~$0.3 |
| Divergence screen, all units (38 batches, 299 pairs) | 10 | Sonnet | ~$2.3 |
| Divergence verify (5 batches, 34 pairs) | 2 | Opus | ~$2.9 |
| Total | 13 | | ~$5.5 |

## Second reading of the translation flags (2026-12-24)

- The flags were read twice, first by Claude Sonnet, then by Claude Opus: 110 flags read, 69 kept, 21 revised, 20 dropped (`tools/transcription/flags_second.py`, `tools/transcription/FLAGS_SECOND_PROMPT.md`; every verdict in `work/flags2/pufendorf-elementorum-1672/summary.json`, which git does not track).
- The second reading stands in `layers/english.json` only. `tools/transcription/en_align_ele.py` rebuilds the layer and its description: it keeps the flags of a unit whose alignment does not change but writes its own description, without the sentence on the second reading. A rebuild would undo the second reading.

## Version 1.4 (2026-12-31): divergences over all units; the preface checked for paragraphs

- Preface (open problem 31.2): Claude Opus read the six page images (`work/open_problems/j34/praef/`, git-ignored) and found one paragraph start, the first line after the heading. The units stay the six pages. The same reading gave one transcription slip: scan 12 "pravatrium" for "prava trium" (`FIXES` in `fix_ele72.py`).
- Divergences (open problem 31.6): `ele_div.py screen work/ele_div2 8 --all --skip work/ele_div`; `ele_div.py verify work/ele_div2 work/ele_div_v2 0 --skip work/ele_div_v --follows 0.45`; `ele_div.py write work/ele_div_v,work/ele_div_v2 2026-12-31 --write`. Screen 299 pairs: other question 227, follows 49, partly 14, diverges 9. Verify: 19 of the 23 flagged pairs kept (83%), none of the 11 low-confidence `follows`.

## Build order

1. `python3 tools/transcription/fix_ele72.py --write` (idempotent), then `python3 tools/transcription/export_tr.py pufendorf-elementorum-1672 ELE72`.
2. `python3 tools/transcription/ele72_data.py work/data/ele72_data.json`.
3. Divergences: `python3 tools/transcription/ele_div.py write work/ele_div_v,work/ele_div_v2 <date> --write` (from the verify outputs; the screens and verifications are in `work/`).
4. `python3 tools/convert_pufendorf_elementorum_1672.py work/data/ele72_data.json`. The converter rewrites this edition's reuse tables without the `toUnit`, `toScore` and `toUnits` that `tools/link_editions.py` added; put the linked copies back (`git show HEAD:<table>`) when the passes did not change. `tools/link_editions.py --to <text>` would also rewrite every other edition's table to the same text.
5. After a correction of the text: `python3 tools/transcription/ele_migrate.py <copy of the old text.json> --write` moves the spans of the passes, glosses and English sentences (set `EXPECT` to the changed units).
6. The English layer: `tools/transcription/en_align_ele.py` rebuilds it but drops the second reading's sentence from the description (above); it is not part of the routine build.
