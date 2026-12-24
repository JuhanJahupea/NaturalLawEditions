# Changelog: carmichael-supplementa-1724

Versions are MAJOR.MINOR. MAJOR goes up when a unit id is retired or takes a new meaning. MINOR goes up for any other change to the text, its layers or its reuse tables. Unit ids are the stable part of a citation. A retired id gets an entry in `aliases` in `edition.json`, and the viewer resolves it.

## 1.5 (2026-12-24)

- Translation flags read a second time (`layers/english.json`): first reading Claude Sonnet, second Claude Opus (`tools/transcription/flags_second.py`, prompt `tools/transcription/FLAGS_SECOND_PROMPT.md`), each flag against its pair and the pairs before and after it. Of 169 flags read, 97 kept, 30 revised (type 13, severity 11, note only 6), 42 dropped (adequate 40, slip 1, misquote 1). The layer had 169 flags and has 127.

## 1.4 (2026-12-19)

- Reuse table against Suárez, *De legibus* 1612 (`passes/suarez-de-legibus-1612.json`, `tools/transcription/suarez_incoming.py`): Carmichael's two citations of Suárez in his observations, I.2.9 (God changes the matter of a natural precept as supreme lord and judge, not as legislator: *De legibus* II.15.20; Carmichael prints "Lib. I." for Lib. II) and I.2.10 (no epikeia in natural law: II.16.7). Label citation. The shared-word pass found no reuse of Suárez's own wording: the four candidates are the Institutes, the Gospel and a common thesis.

## 1.3 (2026-12-15)

- English layer (`layers/english.json`, `tools/transcription/en_extract_car.py`, `tools/transcription/en_align_car.py`). Carmichael's text and observations: Michael Silverthorne's translation (Moore and Silverthorne, *Natural Rights on the Threshold of the Scottish Enlightenment*, Liberty Fund 2002), from the OLL text (title 1707). Pufendorf's text: the English of 1716 (*The Whole Duty of Man*, Liberty Fund 2003), as in the layer of *De officio* 1673, with its alignment and 127 flags; the 1673 sentence spans are carried to Carmichael's text by a character alignment of the two Latin texts. 565 units (all but Praef.16); 1,748 aligned groups.
- Silverthorne's preface, Supplements I–IV, appendix and dedication are aligned with the Latin by sentence length within each unit; the preface by paragraph. The 2002 edition leaves out the end of the preface (the end of Praef.15, Praef.16, the "Vale" of Praef.17).
- Observations: 200 of the 517 in Silverthorne's English, each under its § with Carmichael's mark; four given in part ("…"). The 2002 editors leave out the shorter ones. They arrange the observations by subject and number each (II.4.5.i); the layer places them by that number. Three come from the editors' note 4 to their chapter 20 (I.6.11 (2), I.6.12 (1) and (2)). Carmichael's bracketed paragraphs on advocates and physicians in II.18.10, which the editors print with the observation, stand in the text.
- Translation flags on Silverthorne's text: 42 in 32 units (mistranslation 18, shift 11, addition 5, terminology 3, false friend 3, omission 2; severity 2: 16), Claude Sonnet (`tools/transcription/TRANSLATE_CHECK_PROMPT_CAR.md`). With the 127 of the 1716 text: 169.
- Text: the end of the index on scan 590 ("Urbanitas … Usuræ, i, 15, 11. FINIS.") had run into App.38; `tools/transcription/car24_data.py` now skips it.

## 1.2 (2026-12-14)

- Reuse tables against Grotius 1646, Cumberland 1672 and *De officio* 1673: `tools/link_editions.py` had not run on them. Each row now carries `toScore` (1.0 for all 46 rows) beside its `toUnit`; the units are unchanged.

## 1.1 (2026-12-13)

- Text: small type that the first readers set in the body, found by the collation against 1673, moved to the observations: the end of observation (5) on I.9.12 (scan 228), an observation without a number after I.15.16 (scan 331), two at the end of II.17 (scan 557). An observation with no number and no § heading now stands under the § printed above it: the observation marked * on Carmichael's bracketed addition after II.18.10 moves there from II.18.1. Observations: 517.
- Reuse tables, Latin against Latin, of Carmichael's own words (his preface, the Supplementa, the observations, the Appendix): 52 rows (43 match, 9 possible). Pufendorf, *De officio* 1673: 19 rows, on sections other than the one an observation comments on (32 rows on that section, the observation's lemma, left out). Grotius 1646: 21. Cumberland 1672: 6 (5 possible). Cicero: 4. Seneca: 2. Shared word runs gave 83 candidates; stems near Carmichael's 161 mentions of these authors gave 52 more (`tools/transcription/car_shared.py`). Claude Sonnet read 133 and dropped 81: stock phrases, cross-references, bare citations (`tools/transcription/car_merge.py`).
- Divergences: 69 in 55 units (diverges 38, partly 31; severity 3: 23, 2: 32, 1: 14), where an observation rejects, corrects or qualifies what Pufendorf holds in the section. Claude Sonnet screened all 515 observations on Pufendorf's text; Claude Opus read the 72 it flagged at confidence 0.6 or more and rejected 3 (`tools/transcription/car_div.py`). Each links to the same section of the first edition.
- Collation of Pufendorf's text with the first edition (Lund 1673): 97.5% of the words the same; 406 differences of spelling or abbreviation, 408 other readings (`provenance/collation-1673.json`, `tools/transcription/car_collate.py`).
- Glosses: English for 22 Greek passages (`tools/transcription/jbp_gloss.py --ed carmichael-supplementa-1724`), Claude Sonnet.

## 1.0 (2026-12-13)

First version. Built by `tools/transcription/car24_data.py` and `tools/convert_carmichael_supplementa_1724.py`.

- Base: Edinburgh: Mosman for Paton, 1724, the second edition, the last in Carmichael's lifetime; the British Museum copy (Eighteenth Century Collections microfilm, Internet Archive scan, archive.org bim_eighteenth-century_s-puffendorfii-de-offic_pufendorf-samuel-freih_1724). Glasgow 1718 and the Basel reprint of 1739 were the other candidates (`provenance/PLAN.md`). The Basel reprint (Marroquín copy, archive.org deofficiohominis00carguat) is the check copy.
- Transcription: 572 scans read from the images by Claude Sonnet; Claude Opus read 161 pages again and made 425 corrections, and read 49 pages against the Basel pages and supplied 366 lost letters in braces (`texts/carmichael-supplementa-1724/README.md`).
- Units: the dedication (Ded); Carmichael's preface by paragraph (Praef.1–17); Pufendorf's preface (AP.0, the unnumbered opening, then AP.1–9); Supplementa I–IV by article (S1.1 = Supplementum I, article 1; S2.0 and S3.0 are the openings before article I); Libri I–II by chapter and § (I.5.12 = Liber I, Caput V, § 12), 17 and 18 chapters; the Appendix by thesis (App.0, App.1–38). Each book and chapter has a heading unit (I.0.0, I.5.0) with its title and summary. The § number of the id is the printed § number; the first §, which the print leaves unnumbered, is § 1. Caput V resumes after Supplementum III under the same ids.
- Notes of a unit: Carmichael's observations (514), each under the § its heading names, with its number in brackets as the mark. An observation that runs over a page is one note.
- Each page carries its scan; the page links open it on archive.org. A unit lists every page its text or its notes reach.
- The Elenchus capitum and the errata are transcribed but are not units. The index is not transcribed.
- No English: Silverthorne's translation (Liberty Fund 2002) was not available.
- Not yet: reuse tables, divergences, glosses.
