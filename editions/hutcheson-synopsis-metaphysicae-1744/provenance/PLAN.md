# Plan: Hutcheson, *Logicae compendium*, *Synopsis metaphysicae*, *De naturali hominum socialitate*

Rank 20 of `docs/NLEC_PLAN.md`, series no. 17. Liberty Fund prints the three in English: Francis Hutcheson, *Logic, Metaphysics, and the Natural Sociability of Mankind*, ed. James Moore and Michael Silverthorne, translated by Michael Silverthorne (Indianapolis: Liberty Fund, 2006). Three editions of the collection, one for each text:

| Edition | Text | Base | Siglum | Scans |
|---|---|---|---|---|
| `hutcheson-logicae-compendium-1778` | *Logicae compendium*, with the *Dissertatio de philosophiae origine* | Glasgow 1778 | LOG78 | 109 |
| `hutcheson-synopsis-metaphysicae-1744` | *Synopsis metaphysicae*, second edition, with the *Capitum argumenta* | Glasgow 1744 | MET44 | 132 |
| `hutcheson-de-socialitate-1756` | *De naturali hominum socialitate oratio inauguralis* | Glasgow 1756 | SOC56 | 41 |

This plan is kept here for all three.

## Step 0: the base (2026-12-20)

Liberty Fund's copy texts: *Logicae compendium* (Glasgow 1756), amended in a few places from a student's transcription of 1746–49 (GUL MS Gen. 872), each amendment in a note; *Synopsis metaphysicae*, editio altera auctior (Glasgow 1744), the additions of 1744 to the first edition (1742) in square brackets; the oration in the first print (Glasgow 1730). Liberty Fund prints no Latin.

- *Synopsis metaphysicae*: 1744, Liberty Fund's copy text. ECCO film, archive.org `bim_eighteenth-century_synopsis-metaphysicae-o_hutcheson-francis_1744`, 132 scans, with the *Capitum argumenta* and a list of errata. Other copies on archive.org: 1742 (`…metaphysicae-synopsis-o_hutcheson-francis_1742`), 1749 (`synopsismetaphys00hutc_0`), 1756 (two films), 1762, 1780.
- *Logicae compendium*: archive.org has no copy of 1756 (searched by title, by "philosophiae origine" and by date); HathiTrust and Google Books are closed to this session. Base: the Glasgow reprint of 1778 (ECCO film, `bim_eighteenth-century_logicae-compendium-prae_hutcheson-francis_1778`, 109 scans), one of the five posthumous reprints of 1756. A dark film with show-through. Liberty Fund's amendments from the manuscript are editors' notes and stay out.
- *De naturali hominum socialitate*: archive.org has no copy of 1730. Base: the Glasgow reprint of 1756 (ECCO film, `bim_eighteenth-century_de-naturali-hominum-soci_hutcheson-francis_1756`, 41 scans; the title page is wanting).
- English: Silverthorne's translation from the Online Library of Liberty XML, title 1723 (`Hutcheson_1351.xml`, from `oll-resources.s3.us-east-2.amazonaws.com/oll3/store/titles/1723/`), saved in `work/logic/oll/` with the PDF. It has no page marks of the Latin. Moore's introduction, the editors' notes and the bibliography are left out. The square brackets of the *Synopsis* (the additions of 1744) stay in the English layer.

## Pipeline

- Scans rendered by `tools/transcription/render2.py` into `work/scans/img/LOG78`, `MET44`, `SOC56`; djvu OCR in `work/scans/ocr/`.
- Transcription: Claude Sonnet by `tools/transcription/TRANSCRIBE_PROMPT_HUTLAT.md` (one prompt for the three volumes), a pilot, then batches of about 20 scans. QC against the OCR; a second reading by Claude Opus.
- Units: the *Synopsis* by chapter and by the groups of paragraphs its side notes head; the *Logic* by chapter (its numbered paragraphs are short and often run on); the dissertation by sect; the oration by paragraph. The English layer aligned to the units from the headings of the translation.

## Steps 1–7 (2026-12-20)

- 1. Transcription: Claude Sonnet, a pilot and 13 batches (LOG78 5, MET44 6, SOC56 2); second reading by Claude Opus, 14 batches: 66, 151 and 13 corrections. QC by `tools/transcription/qc_hutlat.py` and `qc_shingle.py` (`texts/<edition>/README.md`).
- 2. Units by `tools/transcription/hutlat_data.py`, built by `tools/convert_hutcheson_latin.py`: LOG78 37, MET44 213, SOC56 36. English layers by `tools/transcription/en_align_hutlat.py`.
- 3. Sources: Hutcheson names Cicero, Pufendorf, Grotius, Cumberland and the ancient schools. The collection holds Cicero (Perseus), *De officio*, DIBP, Cumberland, Carmichael and the *Institutio*. Nothing to transcribe.
- 4. Reuse by `tools/transcription/hutlat_shared.py`, every row read by hand (`hutlat_merge.py`): LOG78 1 of 4, MET44 22 of 38, SOC56 8 of 15. No incoming links: no text of the collection cites the three.
- 5. Divergences: the oration against *De officio* and Grotius (`tools/transcription/soc_div.py`), 4 kept, all from *De officio*. None for the *Logic* and the *Synopsis*: no text of the collection treats logic or metaphysics.
- 6. Glosses of the Greek: LOG78 18, MET44 8, SOC56 3.
- 7. Changelogs 1.0; catalogue; checks.

## Synopsis: the changes of the first edition (1742), version 1.1 (2026-12-29)

Job 7 of `docs/handoff-open-problems/CHANGES_LAYERS.md`. The layer `changes-1742` gives the changes of 1744 against the first edition (Glasgow 1742, archive.org `bim_eighteenth-century_metaphysicae-synopsis-o_hutcheson-francis_1742`, 97 images, leaf n = p. n−3). Glasgow 1749 is posthumous and is left out. Build order, from the repository root:

1. `python3 tools/transcription/hutlat_data.py MET44 work/hutlat/MET44.json`: data.json from the transcription.
2. `python3 -I tools/transcription/met_1742.py collate`: the 1744 text against the two OCRs of 1742 (the djvu XML in `work/met42/dl/`, Tesseract in `work/met42/tess.json`); the places in `work/met42/places.json`; the check list of Silverthorne's square brackets.
3. `python3 -I tools/transcription/met_1742.py read`: round 1, crops in `work/met42/read/`, jobs `work/open_problems/readers/met42_round1.json` (prompt `tools/transcription/READ42_PROMPT_MET.md`): Claude Sonnet reads 281 places, Claude Opus a sample of 63 places the script settles. Outputs in `work/met42/read/out/`.
4. `python3 -I tools/transcription/met_1742.py round2`: round 2, jobs `work/open_problems/readers/met42_round2.json` (prompt `tools/transcription/CHECK42_PROMPT_MET.md`): Claude Opus checks 135 readings on new crops or whole pages. Outputs in `work/met42/read/out2/`.
5. `python3 -I tools/transcription/met_1742.py layer`: `layers/changes-1742.json` and its marks in data.json. It prints the measured error and the bracket check.
6. `python3 tools/convert_hutcheson_latin.py MET44 work/hutlat/MET44.json`: reads the marks back and asserts they match the layer; adds the layer to `edition.json`.

Result: 728 items (404 changed, 185 added, 44 ¶ added, 93 dropped, 2 moved). Error and limits in `CHANGELOG.md` 1.1.

## Checklist

- [x] 0. Witness: base print, scans, second copy, page count, Liberty Fund's copy text
- [x] 1. Transcription and second reader; QC report
- [x] 2. Units, ids, title pages; English layer
- [x] 3. Sources
- [x] 4. Reuse passes; incoming links
- [x] 5. Divergences
- [x] 6. Glosses
- [x] 7. Changelog, catalogue, checks, PR
- [x] Cost: $27.55, 34 agents (transcription $7.96, second reading $18.71, divergences $0.82, glosses $0.06)
