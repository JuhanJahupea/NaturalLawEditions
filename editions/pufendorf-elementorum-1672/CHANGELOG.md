# Changelog: pufendorf-elementorum-1672

Versions are MAJOR.MINOR. MAJOR goes up when a unit id is retired or takes a new meaning. MINOR goes up for any other change to the text, its layers or its reuse tables. Unit ids are the stable part of a citation. A retired id gets an entry in `aliases` in `edition.json`, and the viewer resolves it.

## 1.4 (2026-12-31)

- Divergences from Grotius, the screen extended to every unit (open problem 31.6; `tools/transcription/ele_div.py screen --all`, `verify --skip --follows`, `write` with both rounds). Each unit was paired with the section of Grotius's *De iure belli ac pacis* that shares the most vocabulary with it, unless the first screen held that pair; the preface was one item. Claude Sonnet screened the 299 pairs (`LEAN_DIV_SCREEN_PROMPT_ELE.md`): other question 227, follows 49, partly 14, diverges 9. Claude Opus verified 34 (`LEAN_DIV_VERIFY_PROMPT_ELE.md`): the 23 marked diverges or partly, of which it kept 19, and the 11 marked follows with a confidence of 0.45 or less, of which it kept none. 19 new items (diverges 7, partly 12; severity 3: 4, 2: 12, 1: 3), among them the law of nations as a law distinct from natural law (Def.13.24), the immutability of natural law even for God (Def.13.15), plantings on another's soil (Def.5.22), a community's liability after the offenders' death (Ax.1.9), the ground of ambassadors' inviolability (Def.13.26), the husband's authority in marriage (Obs.5.3) and resistance to a sovereign who seeks a subject's life (Obs.5.17). The layer had 15 items and has 34. No error was measured on a sample; the items are machine judgements, as the layer says. Not compared: a unit against any section of Grotius other than its best match by vocabulary, except the pairs of the first screen; the weakest kept item is Obs.5.16 (confidence 0.5), where the two differ in method only.
- Divergence item Def.12.54: its Grotius passage follows the corrected text of Grotius II.12.13 ("recepit"); the write step places a passage that a later correction changed by its first and last words.
- Text: Praef.2 (scan 12) "pravatrium" corrected to "prava trium". The print sets a narrow space, as Claude Opus read it on the image and archive.org's OCR of the same copy has it; Behme's English translates two words ("three or four words"). A transcription slip, not a misprint. `FIXES` in `tools/transcription/fix_ele72.py`, then `export_tr.py`, `ele72_data.py` and the converter. `tools/transcription/ele_migrate.py` moved the three English sentence spans of Praef.2 after the place by one character; no other span moved.
- The preface was read again on the six page images by Claude Opus for paragraphs (open problem 31.2): the print begins no paragraph after the first line. Its two line-initial sentences after a full stop (scan 12 "Nam quæ", scan 14 "Eum porro") are not set in. The page units Praef.1–6 stay: they divide the preface at its page breaks, the only division the print gives. Behme's three paragraph breaks in the English are his own.

## 1.3 (2026-12-24)

- Translation flags read a second time (`layers/english.json`): first reading Claude Sonnet, second Claude Opus (`tools/transcription/flags_second.py`, prompt `tools/transcription/FLAGS_SECOND_PROMPT.md`), each flag against its pair and the pairs before and after it. Of 110 flags read, 69 kept, 21 revised (type 6, severity 10, note only 5), 20 dropped (adequate 20). The layer had 110 flags and has 90.

## 1.2 (2026-12-15)

- English layer: William Abbott Oldfather's translation (1931) of the Cambridge text of 1672, as revised by Thomas Behme (Liberty Fund, 2009), from the text of Liberty Fund's PDF (OLL title 2220). Units by `tools/transcription/en_extract_ele.py`, aligned with the Latin by sentence length (`en_align_ele.py`): 351 units, 3,320 groups, 3,017 of them one sentence to one. The English §§ agree with the Latin in number throughout. The summary items of each statement pair one to one. The English preface is cut at the six Latin page breaks. Left out: Behme's introduction, note on the text and notes, and the few notes of Oldfather's that he keeps.
- Translation flags: 110 in 84 units (terminology 53, mistranslation 31, shift 10, false friend 7, addition 6, omission 3; severity 2: 34, 1: 76), Claude Sonnet (`tools/transcription/en_flags.py`, `TRANSLATE_CHECK_PROMPT_ELE.md`). Example: Def.12.41, where the English reads *ignominiam* as "ignorance".
- Glosses: the two doubtful Greek readings are settled by the English. Obs.5.23 "Δ. Τ. Θ" is Δόξα τῷ Θεῷ, "Glory to God"; App.0 "παρ{έ}ργῳ" is παρέργῳ.

## 1.1 (2026-12-14)

- Reuse tables, Latin against Latin (`tools/transcription/ele_shared.py`, `ele_merge.py`): Grotius, *De iure belli ac pacis* 1646: 98 rows in 36 units (95 match, 3 possible; verbatim 62, close paraphrase 33). Pufendorf, *De officio* 1673: 95 rows, a later text: they show where *De officio* repeats the *Elementorum*. Seneca: 1. Shared word runs gave 233 candidates; Claude Sonnet read 213 and dropped 39 (the 6 Cicero candidates among them: stock phrases).
- Divergences: 15 in 15 units (diverges 7, partly 8; severity 3: 3, 2: 11, 1: 1), where Pufendorf answers a question of Grotius differently: the sea and its gulfs (Def.5.8–9), right as a moral quality (Def.8.0), the liability of subjects' goods for the state's debts (Def.12.29), treaties and successors (Def.12.31), promises for a wicked act (Def.12.35), hostages (Def.12.45–46), the sponsio of Caudium (Def.12.52), deposit, hire and interest (Def.12.54–57), the ground of natural law (Def.13.14), marital fidelity and incest (Obs.4.27, Obs.5.6). Claude Sonnet screened 74 pairs on 53 §§ (those with Grotius reuse rows and the 40 §§ nearest Grotius by vocabulary); Claude Opus read the 20 it flagged and kept 15 (`tools/transcription/ele_div.py`).
- Glosses: English for 11 Greek passages (`tools/transcription/jbp_gloss.py --ed pufendorf-elementorum-1672`), Claude Sonnet.
- Text: scan 249, "παρ{έ}ργῳ": a broken sort stands for the epsilon; supplied in braces (14 brace places in all).

## 1.0 (2026-12-14)

First version. Built by `tools/transcription/ele72_data.py` and `tools/convert_pufendorf_elementorum_1672.py`.

- Base: Cambridge: Hayes for Creed, 1672, "Editio novissima & emendatissima", with the appendix on the moral sphere; the Berkeley copy (Robbins Collection, Internet Archive scan, archive.org samuelispufendor00pufe). The Hague 1660 and Jena 1669 were the other candidates (`provenance/PLAN.md`). The British Library copy of Cambridge 1672 on microfilm is the check copy.
- Transcription: 365 pages read from the images by Claude Sonnet; Claude Opus read every page again and made 575 corrections; letters the print does not show are supplied in braces in 13 places (`texts/pufendorf-elementorum-1672/README.md`).
- Units: the dedication (Ded); the preface by page (Praef.1–6, the pages unnumbered in the print); Liber I by definition and § (Def.12.5 = Definitio XII, § 5), Definitions I–XXI; the appendix on the moral sphere (App.0), after Definition XVIII; Liber II by axiom and observation and § (Ax.1.3, Obs.4.14), Axioms I–II, Observations I–V. Unit .0 of each definition, axiom and observation holds its statement and the summary of its §§; its title is the statement. Def.0.0 and Ax.0.0 are the headings of the two books. 353 units.
- The § number of the id follows the sequence. Two §§ of Observation IV are misprinted: Obs.4.14 is printed "§. 4.", Obs.4.35 "§. 39."; the text keeps the print.
- Page links open the same page of the archive.org item.
- No reuse tables or layers yet.
