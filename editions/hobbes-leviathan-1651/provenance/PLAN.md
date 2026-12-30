# Plan: Hobbes, *Leviathan* (London 1651)

Edition id `hobbes-leviathan-1651`. Liberty Fund OLL title 869 (`Hobbes_0161.xml`). Scripts `tools/transcription/hob_*.py`, `tools/convert_hobbes.py`. Work folder `work/hobbes/`.

## Step 0: the base (2026-12-30)

Choice: the first edition, London: for Andrew Crooke, 1651, in its first issue, the "Head" (the head ornament on the letterpress title page; Wing H2246). Text: the EEBO-TCP keyed text of that print, TCP A43998 (Phase I, 2003; CC0), keyed from the EEBO film of the Yale copy (image set 55310).

Three editions carry the imprint of 1651: the Head, the "Bear" and the "Ornaments". Only the Head was printed in 1651. The Bear and the Ornaments were printed later with the old imprint (Macdonald and Hargreaves). The Latin *Leviathan* (Amsterdam 1668) is Hobbes's own later version, a different text, not a set of changes to the English.

What was compared:
- The OLL text is the Oxford reprint of 1909 (Clarendon Press, with W. G. Pogson Smith's essay). Its title says "reprinted from the edition of 1651". It prints the errata leaf of the Head, with the note "These errata have been corrected in the text of this reprint." The essay is left out.
- The three EEBO films on archive.org (`hob_shared.IA`: H1 the Head, B the Bear, O the Ornaments) were told apart by the ornament on the title page. All three keep the pagination of the Head, with its faults (pages 247-248 printed twice, 257-260 skipped).
- Spelling, from the archive.org OCR of each film and the OLL text (`tools/transcription/hob_base.py`, `work/hobbes/base_test.json`; counts of the old form against the new): kingdome/kingdom H1 247/24, B 117/147, O 8/236, OLL 258/27; onely/only H1 351/93, B 298/139, O 153/266, OLL 403/108; beleeve/believe H1 54/29, B 22/95, O 0/111, OLL 108/43. The OLL text spells as the Head does. The Ornaments modernizes; the Bear stands between.
- The errata: the OLL text reads the words the Head's errata leaf gives (for example "out of the Church", "but by mediation of humane"), as the 1909 note says.
- The TCP text: its errata leaf (p. [9]) is the one the 1909 reprint prints; its pages match the Head film page for page.

So the 1909 reprint follows the Head, and the Head is the base.

The base text: the coordinator's rule for modernized OLL texts applies. The OLL text modernizes u and v, i and j, VV, the small capitals, and it applies the errata and adds editorial letters in brackets. A complete keyed text of the Head is open (TCP A43998). So the TCP text is the base. The OLL text and the OCR of two copies of the Head (the EEBO film H1; the Smithsonian copy, archive.org `leviathan00hobba`, H2) are check witnesses. Readers see page images only where the TCP text disagrees with both or where neither settles it.

## Witnesses

- Base text: TCP A43998, `work/hobbes/tcp/A43998.xml` (raw.githubusercontent.com, textcreationpartnership/A43998). Not kept in the repository.
- Check text: OLL `Hobbes_0161.xml` (the OLL S3 bucket), `work/hobbes/oll/`.
- Scans: archive.org `leviathan00hobba` (Smithsonian Libraries, colour, 414 images; the page links of the edition), and the EEBO film of the Head, `bim_early-english-books-1641-1700_leviathan-or-the-matter_hobbes-thomas_1651` (407 images, black and white). The OCR of both (djvu XML) places each page and each word.
- The Bear and the Ornaments: archive.org `bim_early-english-books-1641-1700_leviathan-_hobbes-thomas_1651` and `..._1651_0`. Used for step 0 only.

## The selection

The engraved title page (`Fr`), the letterpress title page (`Tit`), the dedication to Francis Godolphin (`Ded`), the contents (`Cn`), the Introduction (`Intr.1-4`), Parts I-IV (chapters 1-47), and A Review and Conclusion (`RC.1-17`). Left out: the errata leaf (applied to the text and listed in the corrections layer), the 1909 essay, notes and index.

## Step 1: the TCP text against the checks (2026-12-30)

`tools/transcription/hob_qc.py` aligns the TCP text with the OLL text chapter by chapter, the margin notes with the text, and sorts every difference:

- Kept as the TCP text, without reading: u/v, i/j and VV (342), case (83), stops (277), spacing (41), hyphens (26), abbreviations (11); words where the OCR of a copy reads with the TCP text (222) or where no OCR verdict was had and the TCP word is common (63). The OLL modernizes these.
- Corrected from the OLL text, recorded in the corrections layer: letters the keyers could not read (`<gap>`), where the OLL word fits the letters they read (283); stops they could not name, where the OLL has one stop there (55); line-end hyphens (83); æ and œ where the TCP keyed ae and oe (168). A space the keyers put beside a gap inside a word ("acc◊ eth") goes.
- Sent to the readers (263; an erratum settles 5 of them, so 258 are read): Greek (59; the keyers did not key it); words where the OCR of a copy reads with the OLL (77) or where no verdict was had and the TCP word is rare (16); stops where the OCR reads with the OLL (34) or the OLL has another stop (29); gaps the OLL does not fit (21); œ in the OLL against ae in the TCP (25); spacing (2). Until the readers are merged, the Greek, the unfitted gaps and the stops in doubt stand provisionally as the OLL has them (108, type "from the 1909 reprint, to be read on the scan").
- Misprints of the print stay as printed ("Disconrse" in I.3.5: the Smithsonian copy prints it so).
- Editors' additions of 1909 not in the print (the errata words, letters in brackets) stay out.

The readers: Claude Sonnet reads each place twice, once on a crop of each copy (`READ_PROMPT_HOB.md`; the crop boxes the words, or the words on either side, by the OCR; the reader is told what the 1909 reprint has, as a pointer only); where the two agree and are sure, the reading stands; else Claude Opus reads both crops (`hob_readers.py merge`). The Greek: Claude Opus, both crops and an enlarged close-up of each (`READ_GREEK_PROMPT_HOB.md`). Three parts are read whole against the TCP text by Claude Opus (`READ_WHOLE_PROMPT_HOB.md`): the folded table of the sciences in chapter 9 (I.9.3; the keyers cut it into fragments), the contents, and the engraved title page.

Results (2026-12-30):
- The two first readings agree and are sure at 139 places. Claude Opus read the other 119 with both crops and the first readings (`READ_SECOND_PROMPT_HOB.md`). At 25 of them a first reader had not found the place on the crop, mostly margin notes: the OCR runs a note into the lines of the text, so the place was looked for again among the margin words only, on the leaf and two leaves either side; where it was not found, the reader got the two halves of the page.
- Of the 199 places outside the Greek: 126 change the TCP text (corrections type "… read from the scan"; 26 not sure), 64 keep it.
- Two press states: at 7 places the two copies differ, both clearly printed, and the lines were reset. The base is the copy the TCP keyed (the Yale copy, on the EEBO film), and its reading stands. The Smithsonian copy reads: II.21.4 "of all causes,) they proceed" (the film: "of all causes,) proceed"); III.33.4 "Prophecy" (film "Prophesie"); III.42.101 "abstaine" and "Idols" (film "abstain", "Idoles"); IV.45.5 "then was" (film "than was"); IV.45.6 "shewed him them thence" (film "shewed him thence"); IV.46.23 "place: As if" (film "place; as if"). The pages: 108, 200, 307, 354 (two places), 374. `PRESS` in `hob_data.py`.
- Not found by either reading: III.33.9, a stop the keyers could not read in a margin note ("the ▪ Chronicles"); the first readers saw a speck, and the 1909 reprint has nothing, so nothing stands (type "from the 1909 reprint, not found on the scans"). IV.46.11, "Graecians" in a margin note on p. 369 (the 1909 reprint "Grœcians"): the TCP text stands.
- The Greek: 59 places read, 19 not sure.
- The table: 24 changes. The keyers keyed a box twice ("Mathematiques", "GEOMETRY", "ARITHMETI QU" under both "By Figure" and "By Number"), cut words short ("ARITHMETI QU", "EN NEERS", "METEOROLOG") and set "Doctrine of Weight" apart from "Mechaniques". The reader's lines give one paragraph a box; the depth of each box in the table is not kept.
- The contents: 2 changes ("Dæmonology"; a space at the page turn). The reader read "Of ihe Rights" (ch. 18): a t whose crossbar did not print. Damaged type is read as the letter meant, so the TCP "the" stays (`WHOLE_FIX` in `hob_data.py`).
- The engraved title page: 8 changes, among them "potestas" (the TCP "postestas"), "quæ", "MALMESBVRY". Not sure: the stops after "Iob" and "41" are too small to read.

## The errata

The errata leaf has 36 entries. 35 are applied (type "erratum of 1651"). The entry for p. 275 l. 30 ("for haven, r. heaven") is not: the TCP text already reads "heaven", and both copies print "haven"; the keyers corrected it. The place of each erratum was found by its page and line on the OCR of the Head film; four by hand where the words recur on the page (`ERRATA_PICK` in `hob_data.py`), three where the keyed text spells otherwise (`ERRATA_FIND`).

## Step 2: units (2026-12-30)

- A unit is a paragraph of the print. Ids: `Fr`, `Tit`, `Ded`, `Cn`, `Intr.n`, `I.<chapter>.<n>` … `IV.<chapter>.<n>` (chapters numbered through the book, 1-47), `RC.n`. 1289 units, median 694 characters, longest 5,012.
- Paragraphs: as in the TCP text, with two joins: a paragraph that starts in lower case continues the one before (III.38.6, after a verse); the binder's note "Place this Table between folio 40. and 41." joins the table (I.9.3). In I.14 the TCP text is right where the OLL splits a paragraph ("For the Testimony of such an Accuser", p. 70, checked on the image).
- Margin notes: in the unit's margin field. 31 notes the print marks with an asterisk in the text: the keyers did not key the asterisks, so the edition has none.
- Pages: the printed page numbers; the front matter in brackets ([i] … [viii]), the folded table as [table]. 397 page breaks. Page links open the Smithsonian copy. The repeated pages 247-248 are kept as printed. The first build dropped the page breaks that fell after a correction of another length in the same unit (it counted the cells after the corrections); each break now keeps its place in the TCP text.
- Unit ids are fixed from version 1.0.

## Layers

- Corrections (`layers/corrections.json`): every change to the TCP text, with the TCP words.
- Glosses: English translations of the Latin and Greek, found by `tools/transcription/sys_gloss.py --ed hobbes-leviathan-1651` and translated by Claude Sonnet. Prompt: `tools/transcription/GLOSS_PROMPT_HOB.md`. 133 passages; 126 translated (67 Latin, 59 Greek), 7 left out by the translator (names, English). The batches carried the Greek of the 1909 reprint; the converter places each gloss again on the text as read (30 Greek passages read anew, 3 Latin ones changed by a ligature or by the title-page reading), and drops the translator's notes on the reprint's Greek.
- No changes layer. The Bear and the Ornaments are later reprints by other printers, not revisions by Hobbes, and their differences are spelling and misprints. The Latin *Leviathan* of 1668 is a different text, not a set of changes to the English.
- No divergences layer. Leviathan does not answer a text of the collection passage by passage. Its long answer to Bellarmine (III.42) is to *De summo pontifice*, which the collection does not hold.

## Reuse

- Humane Nature (London 1684; `hobbes-humane-nature-1684`, EEBO-TCP A43995, `work/hutcheson_occasional/sources/HOB84.json`): the shared-wording screen (`hob_reuse.py screen`, content-word 4-grams) finds only 14 candidates, all of them Bible verses both quote; Claude Opus dropped all. Leviathan rewrites the Elements in new words. So a parallel pass (`hob_reuse.py parallel`): each unit of chapters 1-12 beside the three paragraphs of Humane Nature nearest it by shared word stems (622 pairs, 249 units), read by Claude Sonnet (`PARALLEL_PROMPT_HOB.md`): 157 rows (step P), 36 close paraphrases, 44 loose paraphrases, 77 shared arguments; 147 match, 10 possible; 465 pairs no row. Most rows in chapter 6, the passions (43), and chapter 10, power and honour (19). Each row's reason says where Leviathan changes the point. The nearest paragraphs fall where the known correspondence puts them (Leviathan 1 to Elements 2, 2 to 3, 3 to 4, 4 to 5, 6 to 7 and 9, 8 to 10, 10 to 8, 12 to 11).
- Latin sources and earlier editions (Cicero, Seneca, the Digest, the Institutes, Aquinas, the editions of the collection printed before 1651): the screen finds 2 candidates (Aquinas, Bellarmine *De potestate*), both Vulgate verses; dropped. Leviathan quotes little Latin.
- Citations (`hob_cite.py`): six places where Hobbes names Cicero or Justinian's Institutions and gives their words in English (I.5.7, IV.46.11, I.16.3, II.24.5, II.28.21, II.26.29), each read against the candidate places by Claude Sonnet (`CITE_PROMPT_HOB.md`): 7 rows. Cicero 6: *De divinatione* 2.119 twice (nothing so absurd that some philosopher has not said it), *De oratore* 2.102 (unus sustineo tres personas), *Pro Caecina* 73 and 70 (II.24.5 has two quotations; the reader named the second, `EXTRA_ROWS` in `hob_cite.py`), *Pro Caecina* 100 (exile no punishment). The Institutes 1: Inst. 1.2.5, the emperor's constitutions.

## Incoming

Editions of the collection that name Hobbes or Leviathan (counts of the names in text and notes, `hob_reuse.py hobbes`, `work/hobbes/reuse/hobbes_mentions.json`): Cumberland *De legibus naturae* 1672 (330 Hobbes, 29 Leviathan, 95 units), Pufendorf *De iure naturae* 1688 (212, 11, 145), Thomasius *Institutiones* 1688 (14), Heineccius *Elementa* 1738 (12), Tyrrell *Patriarcha non monarcha* 1681 (11, 1), Carmichael 1724 (8), Turnbull 1740 (8), Hutcheson on laughter 1729 (7), Hutcheson *System* 1755 (6), Sidney *Discourses* 1698 (6), Locke *Two Treatises* 1764 (3, 2), Culverwell 1652 (Leviathan 3), and others with one to four. Not changed here.

## Checklist

- [x] 0. Witness: base text, scans, scope
- [x] 1. TCP text against the OLL text and the OCR; corrections from the OLL; reader batches prepared
- [x] 1b. First readings merged; the table, the contents and the engraved title read whole
- [x] 1c. Second readings by Claude Opus (119 places) merged
- [x] 2. Units, ids, pages
- [x] 3. Glosses merged
- [x] 4. Reuse: parallels with Humane Nature, the screen candidates, the citations
