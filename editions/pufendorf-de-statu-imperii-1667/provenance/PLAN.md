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
