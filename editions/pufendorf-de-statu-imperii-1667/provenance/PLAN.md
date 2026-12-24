# Plan: Pufendorf, *De statu imperii Germanici* ("Veronae" 1667)

Rank 30 of `docs/NLEC_PLAN.md`, series no. 27. Edition id `pufendorf-de-statu-imperii-1667`. Siglum of the transcription: PSI67. Work folder `work/pufendorf_statu/`; script prefix `psi_`.

## Step 0: the base (2026-12-22)

Choice: a 1667 printing of the first text, *Severini de Monzambano Veronensis De statu imperii Germanici ad Laelium fratrem, dominum Trezolani, liber unus*, with the false imprint "Veronae, apud Franciscum Giulium, 1667". The copy is in the Staatsbibliothek zu Berlin. 12mo, [12] leaves + 234 pages.

The first edition proper ("Genevae, apud Petrum Columesium, 1667", published by Adriaan Vlacq at The Hague) could not be reached. Seidler (Liberty Fund 2007) speaks of "numerous Latin 'first' editions since 1667". He checked Bohun against one of them, "the fourth 'Geneva' edition" (Salomon's list, no. 4), and against Fritz Salomon's edition (Weimar 1910), which follows the very first printing.

Options:

1. The first printing, "Genevae" 1667. No scan reachable: archive.org has none. MDZ refuses this session. HathiTrust, Google Books, the Deutsche Digitale Bibliothek, the Halle and Stabikat catalogues are closed to it (bot walls). Not chosen.
2. "Veronae, apud Franciscum Giulium" 1667, Staatsbibliothek zu Berlin. VD17 1:668379E. The SLUB catalogue gives the imprint as "Veronae [i.e. Berolini]: Giulius, 1667". Digitized by the SBB in 2008 ("Preußen 17 digital"), public domain mark, IIIF images reachable. Chosen. At the two places checked it reads with Salomon's first printing (below); its place in his list is not known.
3. "Veronae, apud Franciscum Giulium" 1668, "editio nova, emendata & aucta". Two Google scans on archive.org with OCR: [bub_gb_5zdnxCnLq_8C](https://archive.org/details/bub_gb_5zdnxCnLq_8C) (Rome, 327 images) and [bub_gb_9bFDAAAAcAAJ](https://archive.org/details/bub_gb_9bFDAAAAcAAJ) (Lausanne, 323 images). A revised reprint, not the 1667 text. Not chosen; its OCR is the witness of the shingle check.
4. The editio posthuma, Berlin 1706, Pufendorf's own revision. archive.org [bub_gb_AksQ4N0BfhYC](https://archive.org/details/bub_gb_AksQ4N0BfhYC) and [bub_gb_isCqvsZmPLkC](https://archive.org/details/bub_gb_isCqvsZmPLkC), 265 images each. The plan names 1667. Not chosen as base; Seidler's English of its changes is kept as a separate list (see English).
5. Oldenburger, *Dominus de Monzambano illustratus* ("Utopiae" 1668; archive.org gri_dominusdemon00pufe): the text with a commentary. Not chosen.

What the chosen copy reads at two places where the printings differ:

- III.2 (p. 62): "non ideo bonus paterfamilias statim feudum suum colono donat". Seidler: "the original and subsequent Latin editions have feudum"; the editio posthuma has "fundum". The Verona 1668 reprint also has "fundum".
- VIII.7 (p. 218, image 248): "qui sana consilia istis hominibus suggesserit". Salomon and Denzer read "sana"; Salomon's no. 4, Seidler's copy, reads "profana".
- The German translation of 1667 (below) has "Lehen" and "guten rath" at these places: its Latin read "feudum" and "sana".

## Witness

- Copy: Staatsbibliothek zu Berlin, PPN575569220 (resolver SBB00001A4700000000). METS `https://content.staatsbibliothek-berlin.de/dc/PPN575569220.mets.xml`; images `https://content.staatsbibliothek-berlin.de/dc/575569220-<8-digit image>/full/max/0/default.jpg`, 1275 x 1910 px, grayscale photographs of the open book. No OCR.
- Downloaded to `work/pufendorf_statu/sbb/raw/p<NNNN>.jpg` by `work/pufendorf_statu/sbb/fetch_one.sh` (all 271). Cut to one page each by `tools/transcription/psi_crop.py` into `work/pufendorf_statu/img/p<NNNN>.jpg` (boxes in `img/clips.json`). On 10 images the facing page's strip touches the type; there the cut keeps the 760 px from the outer edge.
- Images: 1–6 binding, covers, endleaves; 7 title; 8 its blank verso (library stamps); 9–28 the Epistola to Laelius, 20 unnumbered pages, running head "EPISTOLA."; 29–30 "INDEX CAPITVM."; 31–264 the text, pp. 1–234 (page = image − 30); 265–271 endleaves, binding.
- Chapters, from the Index: I p. 1 (image 31), II p. 28 (58), III p. 59 (89), IV p. 79 (109), V p. 94 (124), VI p. 150 (180), VII p. 171 (201), VIII p. 200 (230).
- No side notes and no footnotes. Catchwords and signatures. Thin paper: strong show-through. The cut leaves a strip of the gutter or the facing page at one edge of some images.
- Misprint seen: p. 2 "Chersonesi Cimbricae patrem" for "partem".
- Second witness: *Bericht vom Zustande des Teutschen Reichs* ([s. l.] 1667), "itzo durch einen liebhaber der Sachen in eil verdeutschet", the German translation of the same year. Deutsches Textarchiv `pufendorf_bericht_1667` (SLUB Dresden, Jus.publ.Germ.A.479; [8] leaves, 327 pages; CC BY-SA 4.0). Copied from the DTA corpus ZIP that the rank 31 builder downloaded to `work/pufendorf_statu/dta/pufendorf_bericht_1667.TEI-P5.xml`. It has the Epistola, the Index and the eight chapters with their §§. A check for doubtful readings, not a base.

## English

- Liberty Fund 2007: *The Present State of Germany*, tr. Edmund Bohun (London 1696; first issued 1690), ed. Michael J. Seidler. Seidler's introduction, notes and bracketed additions stay out.
- Text of the layer: the Online Library of Liberty XML (title 1890, `Pufendorf_1367.xml`, from the OLL S3 bucket), extracted by `tools/transcription/psi_english.py` into `work/pufendorf_statu/english.json`: Bohun's "To the Reader", his contents, and 106 sections (I.1–VIII.10), with his shoulder headings, his six notes and the 1696 page numbers. Seidler's marks decide what stays; where they do not, the EEBO-TCP text decides. Four changes of Seidler's to Bohun's words that no mark shows (II.10, IV.1 twice, VII.1) are set back to the TCP text (`psi_english.py`, RESTORE).
- Check text: EEBO-TCP A55717 (Bohun's 1690 issue, keyed, CC0), from github.com/textcreationpartnership/A55717. Word similarity of the extraction and TCP: 0.994 to 0.998 per chapter. Every difference is listed on its unit (`tcp`).
- Seidler's translations of the editio posthuma's changes (79 insertions, 108 variants, 69 deletions) are kept apart in `english.json` (`ep`), with his translation of the 1667 Epistola and of the 1706 front matter (`apart`). Bohun did not translate the Epistola. They are not a layer (decision of 2026-12-23): they are a modern editor's work, and the collection does not hold the 1706 Latin. They stay in `work/pufendorf_statu/english.json`, outside the repository. The edition holds Bohun's units only (`provenance/english_bohun.json`).

## Units

- `Tit`, `Ep` (the Epistola), `Index`, then `I.1` … `VIII.10` by the printed §§, the ids of the English layer. 109 units. Built by `tools/transcription/psi_data.py` and `tools/convert_pufendorf_de_statu_imperii_1667.py`.
- The English layer: `tools/transcription/psi_en_align.py` from `provenance/english_bohun.json` (Bohun's units of `english.json`, written by `psi_english.py`). Tit, Ep and Index have no English.
- 15 marks of doubt settled on the images (`psi_data.py`, SETTLE). At VI.6 (p. 161, scan 191) the print reads "liberalitate": a blot covers two letters, and an ascender stands in it (read twice). The 1668 reprint, the German of 1667 ("Freyheit") and Bohun ("Liberties") read "libertate". Kept as printed.

## Sources (step 3)

What the text names: Tacitus (*Germania*), Caesar, Hermann Conring (*De origine iuris Germanici*), "Hippolithus a Lapide" (Bogislaw Philipp Chemnitz), the Golden Bull (1356), the Peace of Osnabrück (1648), the electoral capitulations (Leopold I, 1658), Aristotle once. None of them is in the collection.

Reuse (`tools/transcription/psi_reuse.py`, 2026-12-22): content-word 4-grams against every edition, Cicero, Seneca and the French corpora. 1 candidate (Carmichael II.6.14, "Majestatem sive summam potestatem", a set phrase), dropped. No pass. Carmichael (II.8.12) and Thomasius, *Von den Mitteldingen* (H.1.3, H.1.10) name the book without shared wording.

## The editio posthuma (1706): transcription (Part A, 2026-12-24)

The user's decision of 2026-12-24 replaces the decision of 2026-12-23 under English: the 1706 print is transcribed, so that Seidler's English of its changes can become a layer. Siglum PSI06. Text id `pufendorf-de-statu-imperii-1706` (`texts/pufendorf-de-statu-imperii-1706/`, Part C). Script prefix `psi06_`. Work folder `work/pufendorf_statu/psi06/`.

- Print: *Samuelis L. B. de Pufendorf De statu imperii Germanici liber unus. In usum Regiæ Berolinensis Academiæ cum præfatione in lucem editus cura Jacobi Pauli Gundlingi … Editio posthuma.* Coloniæ ad Spream, sumptibus Johannis Andreæ Rüdigeri, 1706.
- Copy read: archive.org [bub_gb_AksQ4N0BfhYC](https://archive.org/details/bub_gb_AksQ4N0BfhYC), Biblioteca Nazionale Centrale di Firenze, Google scan, 265 leaves (0–264), public domain mark. The item's JP2 images (about 1460 x 2500 px, nearly black and white), its ABBYY OCR (`_djvu.xml`, `_djvu.txt`) and scandata are in `work/pufendorf_statu/ia/bub_gb_AksQ4N0BfhYC/`.
- Second copy: archive.org [bub_gb_isCqvsZmPLkC](https://archive.org/details/bub_gb_isCqvsZmPLkC), Biblioteca Nazionale di Napoli, the same printing. Its OCR is in `work/pufendorf_statu/ia/bub_gb_isCqvsZmPLkC/`, with the image of leaf 22 (`n0022.jpg`). It serves the QC and doubtful places.
- Page map (`tools/transcription/psi06_batches.py`, `work/pufendorf_statu/psi06/pagemap.json`): 0–3 binding and endleaves; 4 title (p. [1]); 5 blank verso; 6–11 the publisher's dedication "Domino Marquardo Ludovico de Prinz", signed Joh. Andreas Rüdiger (gathering ")("); 12–21 Gundling's preface ("Lectori Benevolo S. P."); 22–24 an unsigned preface "Lectori benevolo salutem", pp. [3]–5 (Seidler: "the second preface"); 25–27 Mézeray's letter of 19 August 1666, in French, pp. 6–8; 28–78 the text, pp. 9–59 (page = leaf − 19); 79–80 a second photograph of pp. 58–59; 81–261 the text, pp. 60–240 (page = leaf − 21), ending "FINIS."; 262–264 endleaves and binding.
- Chapters, from the OCR: I p. 9 (leaf 28), II p. 41 (60), III p. 74 (95), IV p. 97 (118), V p. 114 (135), VI p. 174 (195), VII p. 198 (219), VIII p. 231 (252). Chapter VIII has 10 pages against 35 in 1667: the preface of 1706 says the matter on religion at the end of the book was left out.
- The 1706 print has no letter to Laelius and no Index capitum. The § numbers in the OCR follow those of 1667 in chapters I–VII.
- Reading images: `tools/transcription/psi06_crop.py` cuts each leaf to its type area with a 30 px margin, without scaling: `work/pufendorf_statu/psi06/img/p<NNNN>.jpg` (NNNN = leaf), about 1200 x 2060 px; boxes in `img/clips.json`. Leaves 79–80 get no image.
- Gutter: on leaf 22 the Florence copy loses the first letters of each line. The OCR of the two copies, compared line by line, shows such a loss on no other page. The Naples image of the same page is cut to `p0022n.jpg` and given to the readers as a second image.
- Prompts: `tools/transcription/TRANSCRIBE_PROMPT_PSI06.md` (Claude Sonnet, `lean-reader`), `tools/transcription/CHECK_PROMPT_PSI06.md` (Claude Opus, `lean-reader`). Batches: `work/pufendorf_statu/psi06/batches.json`, 22 batches, 255 pages; output `work/pufendorf_statu/psi06/tr/PSI06/s<NNNN>.json`, check logs `tr/PSI06_check/<batch>.json`. The blank verso (leaf 5) is written by `psi06_batches.py`.
- Pilot: batch `psi06_00`, leaves 22–33 (the gutter page, the 1706 preface, Mézeray's French, the title and pp. 9–14). Then `python3 -I tools/transcription/psi06_qc.py` (files, page numbers, markers, § sequence against the 1667 counts, catchwords, the share of each page's 8-letter sequences in the OCR of both copies).
- Prompt test: the builder (Claude Opus) transcribed leaf 29 (p. 10) by the prompt, in `tr/PSI06_test/`, outside the output folder. `psi06_qc.py --dir PSI06_test --scans 29-29` passes; 0.83 of its sequences stand in the Florence OCR, 0.82 in the Naples OCR. The page shows a 1706 addition that Seidler translates (I.1, "Quod adhuc in provincia Scania superest …"). P. 9 reads "ad meridiem Danubio, ad occasum Rheno" (I.1).
- Pilot (2026-12-24): `psi06_00`, leaves 22–33, 12 files. QC: page numbers, markers (LECTORI, MEZERAI, TEXTUS, CAPUT 1, §§ 1–4) and catchwords as the map has them; no mark of doubt. OCR share: median 0.82 (Florence) and 0.83 (Naples); lowest on Mézeray's French italic (0.58–0.69). The leaf 22 letters lost in the gutter were taken from the Naples image; the reader found no other difference between the copies. The check (Claude Opus) listed 52 changes, all a space before a comma: the print sets one before most commas. The transcription prompt now forbids that space; the check prompt no longer lists spacing at punctuation, which the data step sets. Open for Part C: the mark after "MONSIEUR" (leaf 25), a comma or a semicolon.

Decisions of the coordinator (2026-12-24), for Part C:

- Format: variant items take an optional `en: {base, other, by}` (`base`: the translation's words for the base passage; `other`: an English rendering of the other printing's reading; `by`: its translator). The layer entry takes `enTag` (the label of `en.other`) and `otherLater: true` (the other printing is later than the base: its readings are shown as additions, not struck through). The builder writes the change into `docs/FORMAT.md` and `viewer/app.js` and tests it with `node work/viewer_headings/test_headings.js http://localhost:8000/` (all editions: no console error, no difference outside this layer), with screenshots of both focuses.
- Ep: Seidler's English of the letter to Laelius goes into `layers/english.json` as Ep's English, aligned by sentence, and the layer's `panelNote` names Seidler for Ep. Only after the coordinator says the merge of the translation flags is committed: that merge writes the file.
- The 1706 preface "Lectori benevolo salutem" and Mézeray's letter: `placed: false` items on Tit with Seidler's English, which Liberty Fund prints. Rüdiger's dedication and Gundling's preface stay in `texts/pufendorf-de-statu-imperii-1706/` only.

## The editio posthuma (1706): text, collation, layer (Part C, 2026-12-24)

Version 1.2. Commands, in order (Python that reads downloaded files with `-I`):

1. `python3 -I tools/transcription/psi06_apply_check.py --write`: the 73 changes of the second reading, all applied (punctuation 53, long s 13, italics 4, accent 1, word 1, other 1). The first reading is kept in `work/pufendorf_statu/psi06/tr/PSI06_first/`.
2. `python3 -I tools/transcription/psi06_qc.py`: pass. 256 files. §§: I 15, II 15, III 10, IV 9, V 28, VI 9, VII 10, VIII 4. Catchwords that differ: scan 16 "Cor" (scan 17 opens "Consiliarius"); scans 6 and 21 have none. One mark of doubt (scan 49). OCR share median 0.87.
3. `python3 -I tools/transcription/psi06_export.py`: `texts/pufendorf-de-statu-imperii-1706/PSI06.json`.
4. `python3 -I tools/transcription/psi06_data.py`: `work/pufendorf_statu/psi06/data.json`, 105 units (Tit, Ded, Praef, Lect, Mez, I.1 … VIII.4). SETTLE: p. 30 "tanquam" (Naples copy), p. 92 "Romanorum" (a broken n). Three problems reported, facts of the print: § 1 has no printed number in chapters II, III and V (also in I).
5. `python3 -I tools/transcription/psi06_collate.py`: `work/pufendorf_statu/psi06/collation.json`. Spelling folded; regions merged when no more than 2 words apart, or 6 when both have 10 words or more; a unit that shares less than 0.4 of its words is one region (Tit, VIII.1, VIII.4). Counts: orthographic 940 and word division or abbreviation 85 (not listed); changed 899, added 153, dropped 108, one letter 81, whole units dropped 8.
6. `python3 -I tools/transcription/psi06_layer.py`: `layers/changes-1706.json`, 1,251 items, and `work/pufendorf_statu/psi06/seidler_match.json`. Seidler's 256 changes go to the items by the English layer's sentence alignment and a score (place, length, shared stems); 44 placed by hand (MANUAL), each read against the Latin of both prints. 234 items carry `en`. `en.base` is taken from the English layer's own text, so that the viewer finds it; 2 Bohun lines that the layer drops are left out (II.10, IV.1).
7. `python3 -I tools/transcription/psi06_ep_english.py`: Ep's English in `layers/english.json` (Seidler's letter to Laelius, 62 sentences, the greeting first, aligned to 60 Latin sentences: 55 one to one). Other units and flags unchanged. Run it again after any rebuild by `psi_en_align.py`, which writes the layer without Ep.
8. `edition.json`: the layer entry (`tag`, `otherTag` and `baseTag` "1706"/"1706"/"1667", `enTag`, `otherLater: true`), version 1.2, the English panel note.

Viewer (`viewer/app.js`) and `docs/FORMAT.md`, by the coordinator's decision: `en` on variant items, `enTag`, `baseTag` and `otherLater` on the layer entry. The style of `otherLater` is set from app.js (a `<style id="otherLaterCss">`), as `viewer/index.html` was not to be edited.

Checks:

- `node work/viewer_headings/test_headings.js http://localhost:8000/`: 68 editions, no console error. 6 report "page differs from the last commit" (vattel-1773, vattel-essai-1747, burlamaqui-droit-politique-1751, pufendorf-de-officio-1673, grotius-de-jure-belli-1646, carmichael-supplementa-1724). The two pages are identical: the test strips the `id` of `h1.ctitle` from the new page only, and the committed viewer now writes that id too. Output: `work/pufendorf_statu/psi06/test_headings_output.txt`.
- `node tools/check_edition.js pufendorf-de-statu-imperii-1667 work/pufendorf_statu/data.json`: MISMATCH, html of all 109 units, because data.json was built before the 1706 layer and has none of its marks. With those marks taken out (`work/pufendorf_statu/psi06/check_edition_without_1706.js`): OK.
- `node tools/check_links.js`: OK, 220 tables, 20,096 rows, 8,604 link targets opened.
- `work/pufendorf_statu/psi06/shot_layer.js`: both focuses, no console error; screenshots in `work/pufendorf_statu/psi06/shots/`.

## Checklist

- [x] 0. Witness: base text, scans, English text
- [x] 1. Transcription (Claude Sonnet, `lean-reader`, `TRANSCRIBE_PROMPT_PSI67.md`); QC (`psi_qc.py`); second reading (Claude Opus, `CHECK_PROMPT_PSI67.md`, `psi_apply_check.py`)
- [x] 2. Units, ids, English layer
- [x] 3. Sources (none in the collection)
- [x] 4. Reuse passes (no rows kept)
- [ ] 5. Divergences: not run
- [x] 6. Incoming links (none)
- [x] 7. Build; checks; changelog. No glosses: no Greek, the few German words are explained in the Latin. Translation flags: 345 in 95 units, read by Claude Sonnet (`TRANSLATE_CHECK_PROMPT_PSI.md`), merged by `psi_flags.py`
- [ ] Cost: the main session has the figures of the reading passes
- [x] 1706, Part A: scan, images, page map, prompts, batches, prompt test (2026-12-24)
- [x] 1706: transcription (Claude Sonnet) and second reading (Claude Opus); QC
- [x] 1706: text `texts/pufendorf-de-statu-imperii-1706/`; collation with 1667; variants layer with Seidler's English; Ep's English; version 1.2 (2026-12-24)

## Second reading of the translation flags (2026-12-24)

- The flags were read twice, first by Claude Sonnet, then by Claude Opus: 345 flags read, 236 kept, 86 revised, 23 dropped (`tools/transcription/flags_second.py`, `tools/transcription/FLAGS_SECOND_PROMPT.md`; every verdict in `work/flags2/pufendorf-de-statu-imperii-1667/summary.json`, which git does not track).
- The second reading stands in `layers/english.json` only. `tools/transcription/psi_en_align.py` rebuilds the layer and its description: it keeps the flags of a unit whose alignment does not change but writes its own description, without the sentence on the second reading. A rebuild would undo the second reading.
