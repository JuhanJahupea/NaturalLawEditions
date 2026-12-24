# Plan: Suárez, *Tractatus de legibus ac Deo legislatore* (Coimbra 1612), selections

Rank 14 of `docs/NLEC_PLAN.md`, series no. 38. Edition id `suarez-de-legibus-1612`, siglum LEG12. Two companion editions hold the other two works of the volume: `suarez-defensio-fidei-1613` (DFI13) and `suarez-de-triplici-virtute-1621` (TRV21).

## Step 0: the base (2026-12-18)

Choice: the first edition, Coimbra: Diego Gomez de Loureyro, 1612 (colophon 1611). Folio, two columns, printed side notes.

- Liberty Fund prints the Carnegie translation (1944). Its note on the translation: "made from the following editions: *De legibus ac Deo legislatore*, first edition, Coimbra, 1612; *Defensio fidei* ..., first edition, Coimbra, 1613; *De triplici virtute theologica* ..., first edition, Coimbra, 1621." Carnegie's vol. I is a photographic reproduction of the selections from these prints, with a list of errata.
- Other editions: Lyon: Horace Cardon, 1613 (archive.org [tractatusdelegib00suar_1](https://archive.org/details/tractatusdelegib00suar_1), 784 images) and 1619 ([bub_gb_JADLDb1rjwsC](https://archive.org/details/bub_gb_JADLDb1rjwsC)); the Opera omnia (Venice 1740–51; Paris: Vivès 1856–61); the Corpus Hispanorum de Pace edition of parts. Pink checked the translation against the CHP text. It is in copyright.
- Scope: what Liberty Fund prints, no more (the open proposal of `docs/NLEC_PLAN.md`, Decisions).

## Witnesses

- Base: Boston College, Burns Library copy, archive.org [tractatusdelegib00suar](https://archive.org/details/tractatusdelegib00suar): 1,314 images at 375 ppi (2636 × 3928 px), hOCR. Signatures ¶⁴ A–5Q⁶. Running heads: "Lib. I. De natura legis in communi." on even pages, the chapter title on odd pages. Column letters A–D in the gutter. Side notes on the outer margin: the paragraph number, a summary, the authorities cited.
- Leaf = archive.org image number (n0 = the first). Printed page = leaf − 13 from Book I to Book VII.
- Check copy: Lyon 1613, for pages the base scan leaves in doubt.
- English: *Selections from Three Works*, ed. Thomas Pink (Liberty Fund, 2015), the translation of Gwladys L. Williams, Ammi Brown and John Waldron, revised by Henry Davis (Carnegie, 1944). OLL [selections-from-three-works](https://oll.libertyfund.org/titles/selections-from-three-works). The OLL website answers 403 to this session; the XML and the PDF are on OLL's S3 store (see the English layer below).

## The selections (from the Carnegie contents)

| Part | Chapters | Leaves |
|---|---|---|
| Title page | | 6 |
| Dedication to Afonso Furtado de Mendoça, bishop of Egitania | | 10–12 |
| Prooemium | | 14–18 |
| Book I, *De lege in communi* | 1–7, 9, 12, 18 (8, 10–11, 13–17, 19–20 omitted) | 20–56, 59–68, 73–78, 91–98 |
| Book II, *De lege aeterna, naturali, ac iure gentium* | all, 1–20 | 112–207 |
| Book III, *De lege positiva humana* | 1–4, 32–33 | 209–226, 345–358 |
| Book VI, *De interpretatione, cessatione et mutatione legis humanae* | 9 | 677–686 |
| Book VII, *De lege non scripta, quae consuetudo appellatur* | all, 1–20 | 783–878 |

304 leaves. The ranges take in the pages where an omitted chapter ends or begins; the units drop the omitted text. Chapter starts found by the running heads of the hOCR (`work/suarez/leg12.*`).

## Left out

- The licences and censurae (leaves 8–9), the index of books (13), the chapter indexes before each book, the omitted chapters, Books IV, V, VIII–X.
- Pink's introduction and notes; the Carnegie translators' notes in square brackets.

## Units (settled at step 2, 2026-12-18)

- `I.2.7` = Book I, chapter 2, § 7; `II.0.n` = the paragraphs of a book's introduction (the viewer calls chapter 0 "intr."); `Tit`, `Ded.n`, `Pro.n`. TRV21: `XVIII.1.3` = De fide, disp. XVIII, sect. 1, § 3. The §§ are numbered in order, as Carnegie numbers them, except in II.6.19–24 and II.14.18–19, where Carnegie divides and joins §§ (see the English layer): the translators note each misprinted number ("The Latin text incorrectly has '34'"). The printed number, where it differs, opens the unit's margin. Unnumbered paragraphs where the print skips a number get it (LEG12 II.5.6, VII.3.4, VII.8.2–3; DFI13 III.5.13). Checked against the § numbers of the Carnegie translation in the OCR of an archive.org copy of the Liberty Fund book (used for the numbering only).

## English layer (step 2, 2026-12-23)

The same method for the three editions; the counts of the other two are in their plans.

- Source: the Online Library of Liberty XML of *Selections from Three Works* (title 2740, `https://oll-resources.s3.us-east-2.amazonaws.com/oll3/store/titles/2740/Suarez_Selections1639.xml`; bytes and SHA-256 in `README.md`). The PDF of the same store (`Suarez_Selections1639_LFeBk.pdf`) was downloaded and not used: the XML holds the same text with its structure. Both are in `work/suarez_en/dl/`, which git ignores.
- The translation: Gwladys L. Williams, Ammi Brown and John Waldron, "with certain revisions by Henry Davis, S.J.", first published in 1944 by the Carnegie Endowment for International Peace (The Classics of International Law). Its note on the translation: Brown made preliminary translations of many chapters; Williams gave all chapters but those of Book VII their final form; Waldron translated Book VII; Davis read the whole and revised the theological terms and the references. Pink checked the translation against the Corpus Hispanorum de Pace texts and Deuringer's *De fide* and made "some silent corrections" (his Note on This Edition). The English is a modern translation. The collection uses it under its academic and fair-use terms (`docs/NLEC_PLAN.md`, Decision 3), as it uses Liberty Fund's other translations.
- Extraction: `tools/transcription/suarez_en_extract.py` (run with `python3 -I`) writes `provenance/english_carnegie.json` for each edition and the log `work/suarez_en/brackets.tsv`.
  - Left out: Pink's introduction, the Carnegie note on the translation, Pink's note on this edition, the contents, the bibliography and the index; the addresses that open the dedications (the Latin has them in the division title); the trailer "praise be to god".
  - Footnotes: the translators' and the reviser's notes (in square brackets, signed "Tr.") and Pink's notes (without brackets) are left out: 795 in this edition. Suárez's own notes are kept where Pink marks them as "in Suárez's original"; this edition has none.
  - Page markers: Liberty Fund's page breaks are taken out of the text. The page where the English of a unit begins is kept as the unit's `page`, which the English panel shows as "p. {page}", so that a reader can find the passage in Pink's book.
  - Square brackets. The brackets in the text are the Carnegie translators' (their note on the translation: "Within the parentheses, extensions and corrections have been added in square brackets"). Pink marks nothing of his own in the text: his corrections are silent and his notes are footnotes. Taken out, brackets and contents: the translators' references and corrections of references (736 in this edition: chapter, verse, question, article, law and page numbers, "ibid.", "supra", "et seq.", a title with a number), the gap marks "[. . .]" (39), and the bracketed § numbers, which start units. Kept, in their brackets: the words the translators supply for the sense (1,502: "so, too, does [the power of] every legislator"). The English sentences rest on them and often do not parse without them; the brackets show that the Latin has no word for them. Where such a bracket ends in a reference after a dash, the words stay and the reference goes. Every bracket and its verdict is in `work/suarez_en/brackets.tsv`.
  - Suárez's references, which the translators set in the text in parentheses, stay in the text.
  - The italic subheadings that open a § or a paragraph are the translators' renderings of Suárez's side notes. They are taken out of the sentences and kept as the unit's notes (720).
  - Typography: small capitals as capitals, italics as plain text, the translators' ". . ." as printed.
- Units: the English §§ carry Carnegie's numbers and go with the Latin units of the same id. Where a preface or an introduction has more English paragraphs than Latin units, the division is aligned as one sequence: the Prooemium (12 English paragraphs, 7 Latin units), the introductions of Books I (2, 1), II (6, 1) and VII (4, 1). The introduction of Book III has § numbers in both texts. Two runs of §§ do not pair one to one, and each is aligned as one sequence with the Latin unit starts as hard boundaries:
  - II.6.19–24. The print numbers these paragraphs 9, 11–15; the edition numbers them 19–24 in order. Carnegie supplies "[20.]" inside the Latin § 19 (at the side note "An Deus pótuerit nõ prohibere", "Whether God can have abstained from prohibiting"), numbers the print's 11 as 21, and runs the Latin §§ 23 and 24 together as its § 24. The Latin units II.6.20–22 hold Carnegie's §§ 21–23; II.6.23 and II.6.24 hold its § 24.
  - II.14.18–19. Carnegie starts § 19 inside the Latin § 18 (at the side note "Solutio"), and its § 19 takes in the Latin § 19.
  The §§ were paired by a dynamic programme over their lengths, with a bonus for the same number (`tools/transcription/suarez_en_align.py`, `pair`).
- Alignment (`tools/transcription/suarez_en_align.py`, run by the converter): Latin sentences split at a full stop, question or exclamation mark before a capital, not after one of 399 abbreviations of the three prints (most found in the texts: a word followed by a small letter or a number in at least three cases of ten), not inside a reference ("de libert. Christian. cap. 10."), and not after a number unless the next word opens a sentence. English sentences by the splitter of `en_align_tho.py` with the abbreviations of the Carnegie references, not across a paragraph. Groups by Gale-Church length costs (`praedae_align.py`) with C = 1.4369 English characters per Latin character, and a bonus for shared numbers (arabic in the Latin, arabic or roman in the English) and names (the first letters of a capitalised word: "Caiet." and "Cajetan"). Flags are kept for a unit whose sentences and groups do not change.
- Result: 812 units, all with English. 5,409 Latin sentences, 7,368 English sentences, 4,860 groups (3,009 one to one), 720 notes. A reading of 30 groups drawn at random from the three editions found all 30 right.
- Translation flags: `tools/transcription/suarez_en_flags.py batches` wrote `work/suarez_en/flags/batch_NN.json` (66 batches for the three editions, 1,045 units, 6,164 alignment groups); the prompt is `tools/transcription/TRANSLATE_CHECK_PROMPT_SUA.md` (the sense only, at most two flags a unit). 33 readers (Claude Sonnet) took two batches each (2026-12-23). `suarez_en_flags.py merge` put 306 flags into the three layers. Five readers' quotations differed from their group in a letter, a quotation mark or the group number; its FIX list corrects them, and no flag was dropped. This edition: 239 flags in 207 of 812 units (mistranslation 165, terminology 39, shift 21, addition 11, false friend 3; severity 1: 92, 2: 138, 3: 9). Machine judgements, not checked by hand.

## Sources (planned at step 0)

- Cited on almost every page: Aquinas, *Summa theologiae* I–II qq. 90–97; Aristotle; Augustine; Isidore; Cicero; the Digest, Codex and Institutes; the Decretum and Decretals; Vitoria, Soto, Covarruvias, Vázquez, Molina, Bellarmine.
- In the collection: Cicero and Seneca (`cicero-latin`, `seneca-latin`); Justinian (`digest-latin`, `institutes-latin`, `codex-latin`).
- Incoming links: Grotius, Cumberland and Culverwell (rank 15) cite *De legibus*.

## Steps 3–7 (2026-12-18 to 2026-12-19)

- Sources (`tools/transcription/suarez_segments.py`): Cicero, Seneca, the Digest, Codex and Institutes (as for Grotius); Aquinas, *Summa theologiae* I-II qq. 90–97 and II-II qq. 1–16, 34–43, 57–60, Leonine text from the Corpus Thomisticum (`tools/transcription/aquinas_sources.py`), 1,575 segments.
- Reuse (`suarez_shared.py`, `suarez_merge.py`): shared word runs; every candidate read by Claude Sonnet. Aquinas 75 rows, Digest 34, Cicero 13, Codex 9, Institutes 2 (133).
- Divergences (`suarez_div.py`): Claude Sonnet screened 243 units against the articles of the *Summa* they cite or share wording with; Claude Opus verified 41; 24 kept (7 diverges, 17 partly).
- Incoming links: shared wording with Grotius 1646, Cumberland 1672 and Carmichael 1724 (bases jbp, cum, car) gave 16 candidates, all common quotations (Augustine, Cicero, the Digest, the Institutes, the Bible) or set phrases. Grotius cites III.10 and III.18, outside the selections. Carmichael's two citations (II.15, II.16) are written as rows of his edition (`tools/transcription/suarez_incoming.py`).
- Glosses: one Greek word (`suarez_glosses.py`).
- Translation flags: see the English layer.
- Cost (the three editions, steps 0–7; `tools/agent_cost.py`): 81.9M agent tokens with cache reads, $100.34. Transcription 65.7M ($61.68), second reading 13.2M ($29.48), reuse check 0.75M ($1.15), divergences 2.2M ($8.01; screen $3.95, verify $4.06). Glosses and the two incoming citations: no agents.

## Checklist

- [x] 0. Witness: base print, scans, check copy, Liberty Fund's copy text
- [x] 1. Transcription and second reader; QC report
- [x] 2. Units, ids, title pages; English layer (units and build 2026-12-18; English layer 2026-12-23)
- [x] 3. Sources
- [x] 4. Reuse passes
- [x] 5. Divergences
- [x] 6. Incoming links
- [x] 7. Build; glosses; translation flags; catalogue; checks; changelog (2026-12-19; translation flags 2026-12-23)
- [x] Cost: agent calls and tokens per step

## Second reading of the translation flags (2026-12-24)

- The flags were read twice, first by Claude Sonnet, then by Claude Opus: 239 flags read, 187 kept, 38 revised, 14 dropped (`tools/transcription/flags_second.py`, `tools/transcription/FLAGS_SECOND_PROMPT.md`; every verdict in `work/flags2/suarez-de-legibus-1612/summary.json`, which git does not track).
- The second reading stands in `layers/english.json` only. `tools/suarez_convert.py`, which builds the edition with `tools/transcription/suarez_en_align.py`, rebuilds the layer and its description: it keeps the flags of a unit whose alignment does not change but writes its own description, without the sentence on the second reading. A rebuild would undo the second reading.
