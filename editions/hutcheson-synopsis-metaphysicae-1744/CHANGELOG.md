# Changelog: hutcheson-synopsis-metaphysicae-1744

Versions are MAJOR.MINOR. MAJOR goes up when a unit id is retired or takes a new meaning. MINOR goes up for any other change to the text, its layers or its reuse tables. Unit ids are the stable part of a citation. A retired id gets an entry in `aliases` in `edition.json`, and the viewer resolves it.

## 1.1 (2026-12-29)

- New layer `changes-1742` (variants, off by default): the changes of this text, the second edition (Glasgow 1744), against the first (Glasgow 1742). 728 items: 404 changed in 1744, 185 added in 1744, 44 ¶ added in 1744, 93 dropped in 1744, 2 moved in 1744. A rewording gives the 1742 words, struck through before the 1744 words. A passage 1744 dropped gives the 1742 text. Each item links to its 1742 page. The text does not change. Built by `tools/transcription/met_1742.py layer`; `tools/convert_hutcheson_latin.py` reads the marks back from data.json and checks them against the layer.
- 1742: archive.org bim_eighteenth-century_metaphysicae-synopsis-o_hutcheson-francis_1742, 97 images; pp. 1–89 on leaves 4–92. Glasgow 1749 (`synopsismetaphys00hutc_0`) is posthumous and is left out.
- How it was found. Two OCRs of the 1742 scan (its djvu text and Tesseract) were collated with this text, as letters only, unit by unit. Where both OCRs agree on a difference, the layer takes their words (233 items). Claude Sonnet read 281 places on the 1742 page images: where the OCRs disagree, long differences, changes of word order, passages 1744 dropped, the title page. Claude Opus checked 135 of these readings on new crops or whole pages: 83 right, 47 corrected (10 of them in line ends or stops only), 4 passages absent, 1 unsure. Where Claude Opus corrected a reading, its reading is taken. Claude Opus also read a sample of 63 places that the script settled alone. Items by source: Claude Sonnet 263, the OCR 233, the collation 117, Claude Opus 115.
- Measured error of what the layer takes without a reader (the Claude Opus sample, and the round 2 sample of Claude Sonnet readings):
  - the words of both OCRs: 20 of 20 places right. In round 1, 19 of 20: a word both OCRs misread (ififinitum) led to a rule that drops an OCR word no Latin text has when it is near the 1744 word.
  - the additions the collation found: 9 of 20 right as found. In 9, 1742 has 1 to 6 of the words (32 of 944 words, 3 %), mostly at an edge: a capital, or a line at a page end that the OCR lost. In 2 more, 1742 has other words in place of a part (a four-word rewording; a one-word change next to the addition). 67 additions were not read. A rule leaves out a word at an edge of an addition where the OCR of 1742 has it (6 words in these 67). Where the OCR of 1742 has a few other words beside an addition no reader saw, the card says so (6 items).
  - the places the script took as unchanged: 20 of 23 right. Missed: one word more in 1742 (sunt), one word longer (reputantes), and a chance match inside an addition.
  - the readings of Claude Sonnet that the OCR supports: 19 of 20 right, 1 unsure. All 31 readings of words the OCR lacks were right.
- Moves: 1744 moved I.4.3 to I.4.7 (1742 pp. 23–25, after the liberty passage) and II.3.0 to II.3.9 (1742 pp. 27–32, in Pars II cap. I after II.1.2). A card marks each. The 1742 paragraphs on God's justice and veracity (p. 87, after III.5.7) are rewritten in 1744 as III.4.12 and III.4.14; the cards say so.
- The title page is given as 1742 prints it. 1742 has no Capitum argumenta.
- Check list: Silverthorne's square brackets in the English layer mark the 1744 additions in the English. Of the 46 bracketed passages of six words or more, 41 have an item. Brackets 6 and 29 are additions of 1749 (editors' notes); 21, 33 and 38 are side notes, not compared. Bracket 23 is marked only in part: both OCRs have its last sentence on 1742 p. 47.
- Unsure: 1742 p. 38 (II.1.16) may print diccbantur for dicebantur (a faint letter); the layer gives no change there.
- Not compared: capitals, accents, punctuation, italics, word division, spelling (i and j, u and v, ae and e, double letters, quum and cum), Greek, the side notes of 1742, headings, the errata of both prints. Misprints of either print stay as printed (1742 voluptatnm, stimumulare, contititu). Rewordings are given where a reader saw them or both OCRs agree; elsewhere a recast sentence shows as an addition.

## 1.0 (2026-12-20)

First version. Built by `tools/transcription/hutlat_data.py` and `tools/convert_hutcheson_latin.py`.

- Base: the second edition, *editio altera auctior* (Glasgow 1744), Liberty Fund's copy text. British Library copy, ECCO film (archive.org bim_eighteenth-century_synopsis-metaphysicae-o_hutcheson-francis_1744). The imprint, which the title page lacks, is from Gaskell's bibliography of the Foulis press (`provenance/PLAN.md`).
- Transcription: 132 pages read from the images by Claude Sonnet; Claude Opus read all of them again and made 151 corrections (`texts/hutcheson-synopsis-metaphysicae-1744/README.md`). 15 marks of doubt remain, where the film's strip of the facing page hides the edge.
- Reading text: long s as s; line-end hyphens joined; the quotation marks at the line starts of a quotation dropped; no space before a comma, colon, semicolon, question or exclamation mark. Pp. 119–120, misbound in this copy, stand in printed order.
- Units: the title page (Tit), the *Capitum argumenta* (Arg), the errata (Err), and the text of Parts I–III by chapter and by the groups its side notes head (I.1.1; the text before a chapter's first side note is I.1.0; Part III's opening is III.0.0). 213 units. The side notes stand as the units' margin text and titles. The errata are not applied.
- English layer: Silverthorne's translation (Liberty Fund 2006), from the Online Library of Liberty XML, aligned by sentence to 212 units (1,118 sentences); the errata have none. Liberty Fund's square brackets, which mark the additions of 1744, are kept.
- Reuse: 22 rows, read by hand (`tools/transcription/hutlat_shared.py`, `hutlat_merge.py`). Cicero: 16. Part III ch. 1 follows the argument from design of *De natura deorum* II: 13 rows (2.87–2.150), and *De finibus* 5.48 (III.1.13). The others: *De natura deorum* 1.27 (I.3.13) and *De finibus* 2.99 (II.2.14). Hutcheson's *Institutio* (1745): 6 phrasings the two textbooks share. Left out: 16 runs of four or five shared words.
- Divergences: none. No text of the collection treats metaphysics.
- Incoming links: none. No text of the collection cites the *Synopsis*.
- Glosses: English for 8 Greek passages.
