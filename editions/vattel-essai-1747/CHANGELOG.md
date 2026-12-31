# Changelog: vattel-essai-1747

Versions are MAJOR.MINOR. MAJOR goes up when a unit id is retired or takes a new meaning. MINOR goes up for any other change to the text, its layers or its reuse tables. Unit ids are the stable part of a citation. A retired id gets an entry in `aliases` in `edition.json`, and the viewer resolves it.

## 1.8 (2026-12-30)

- Citation rows (`passes/additions.json`, step CG; `tools/transcription/cg_rows.py`): 2 rows labelled citation, in 2 units. Each is a place the edition names in another text of the collection, read against the cited unit and found to hold the point.
- By table: Cicero 2 (a new table).
- Method: the citations were found and resolved by script (`tools/transcription/cg_extract.py`, `cg_targets.py`, `cg_sources.py`). Claude Sonnet read each against the citing passage and the cited unit; Claude Opus read a third of them again, and the cases Claude Sonnet called unsure (`CG_CHECK_PROMPT.md`, `CG_CHECK_PROMPT_R2.md`, `CG_CHECK_PROMPT_FULL.md`). A row stands only where the last reading found that the unit holds the point. `passage` is the reader's citing passage, found in the unit (in the note of the citation, or in the text it is called from); `source` is the reader's words from the cited unit. `toUnit`, for a table against an edition, is the cited unit.
- Left out: a citation whose place a row of the table already holds, and a second citation of the same place in the same part of a unit.
- New source families in `edition.json`: Cicero (C).

## 1.7 (2026-12-30)

Built by `tools/transcription/essai_1863.py`, `tools/transcription/essai_data.py` and `tools/convert_vattel_essai_1747.py` (order in `provenance/PLAN.md`, new).

- Layer "1863 reprint", new (`layers/changes-1863.json`): Pradier-Fodéré's reprint of the Essai and the Dissertation in *Le droit des gens* (Paris: Guillaumin, 1863), t. I, pp. 1–46, against this text. 88 items: 54 changed, 13 dropped, 9 added, 3 notes added, 1 note changed, 1 reference moved into a note, 2 paragraphs divided (1863 begins §§ XXVIII and XXXII inside §§ 27 and 31), 2 half-titles, and 3 misprints of 1747 that 1863 corrects (propros, diviendroit, lorqu'elle; the text keeps them). Liberty Fund's English, the edition's English layer, translates the 1863 text, so the layer shows where the source of the English differs from this text. 1863 is not a revision by Vattel: it reprints the Paris text of 1838 (d'Hauterive; Hoffmanns 1835 and 1838), as its avant-propos says.
- How it was found: the three archive.org scans of 1863 (`ledroitdesgenso01fodgoog`, `bub_gb_hz4YI9IV6_QC`, `bub_gb_2iie98wAuX0C`), their OCR collated with each part of this text, word by word, by script. 999 places where an OCR differs; 288 where an OCR reads other real words. The vote of the three OCRs set aside 196 (spelling, word division, one OCR's error, noise), held 43 changes and left 49 to read. Claude Sonnet read those on crops of two scans (42 places) and the 25 pages of the titles and footnotes; Claude Opus checked.
- Error measured: Claude Opus read 13 of the 42 places again, blind: the same changes in all 13. It read 10 of the 43 changes the vote held: all 10 are on the page (one, Socrate for Socrates, is spelling and is not listed). Every added or changed note was checked against the OCR text of the notes (two scans or three).
- Not compared: spelling, accents, capitals, punctuation, italics, the roman paragraph numbers and the styling of references in the notes. Pradier-Fodéré's notes (P. P. F., pp. 38, 45–46) are left out. Not found: changes that all three OCRs misread in the same way. The Dialogue is not in 1863.
- Base doubts: "présérer" (E.26), "disférens" and "a plupart" (Diss.14) may be misreadings of the 1747 transcription (a long s for an f; a lost capital L). They are listed as 1863 changes, with the doubt in the item. The base was not checked against a copy of 1747.
- `tools/transcription/essai_data.py` writes the layer's marks into data.json; the converter reads them back and checks them against the layer. The text and the reuse tables are unchanged.

## 1.6 (2026-12-24)

- Translation flags read a second time (`layers/english.json`): first reading Claude Opus, second reading by a second Claude Opus reader (`tools/transcription/flags_second.py`, prompt `tools/transcription/FLAGS_SECOND_PROMPT.md`), each flag against its pair and the pairs before and after it. Of 326 flags read, 271 kept, 33 revised (type 7, severity 21, note only 5), 22 dropped (adequate 22). The layer had 326 flags and has 304.

## 1.5 (2026-12-24)

- 61 of the 127 rows on Barbeyrac's French of Pufendorf (PUF34, 1734) now also name the § of Pufendorf's Latin, *De jure naturae et gentium* (Amsterdam 1688; the collection's edition `pufendorf-de-jure-naturae-1688`), that the source passage translates (`repeats`, route `translation`: `tools/transcription/djn_map.py`, set by `tools/link_editions.py --to pufendorf-barbeyrac-1734`). The row card links to the Latin §, and the Latin edition lists the row under it. The French passage, its quotes and the row's locus stay as they were.
- No link: 55 rows on Barbeyrac's notes and 11 on his preface.

## 1.4 (2026-12-11)

- The table against Barbeyrac's *Devoirs de l'homme et du citoyen* carries a `dating` header (`tools/source_dating.py`). The viewer names the source "Pufendorf, Les devoirs de l'homme et du citoyen, trad. Barbeyrac (1707; the printing of 1756)" and says in each row card that the translation first appeared in 1707, that Barbeyrac revised it until his death in 1744, and that the collection holds the printing of 1756. The rows are unchanged.

## 1.3 (2026-12-02)

The edition holds the three early essays Liberty Fund prints with *The Law of Nations* (2008). The id `vattel-essai-1747` stays; the title widens. No unit id changes.

- New division `Diss`: the *Dissertation sur cette question: Si la loi naturelle peut porter la société à sa perfection, sans le secours des loix politiques* (*Le loisir philosophique*, 1747, pp. 71–94): title (Diss.0) and §§ 1–20. Transcribed from the same copy as the Essai (`texts/vattel-loisir-1747/LOI47.json`, scans 87–110), read again by a second reader against the images: 23 changes in 3,308 words, no word misread.
- New division `Dial`: the *Dialogue entre le Prince de ******* & son Confident, sur quelques parties essentielles de l'Administration publique* (*Amusemens de littérature, de morale et de politique*, La Haye 1765, pp. 20–48; the sheets of the *Mélanges*, Neuchâtel 1760): title (Dial.0) and one unit per printed page (Dial.20–48); each of the 64 speeches opens a paragraph. `texts/vattel-amusemens-1765/AMU65.json`; second reading: 18 changes in 5,162 words, one word misread.
- The Amusemens title page; each title page has a label. The Loisir title page now shows (it stood before E.0, a heading).
- English: Hochstrasser's Dissertation and Goodwin's Dialogue (Liberty Fund, pp. 773–796), aligned by sentence (the Dialogue by its speeches); 168 translation flags (Dissertation 52, Dialogue 116; severity 3: 6).
- Reuse: 172 rows written by Claude Opus readers, then read by a second reader: Dissertation 54 match, 49 possible; Dialogue 21 match, 57 possible; 3 rejected. Barbeyrac's Pufendorf 73, Wolff, *Philosophia practica universalis* 39, Barbeyrac's *Devoirs* 30, Burlamaqui 1747 18, Barbeyrac's Grotius 9.
- New table to Vattel's *Droit des gens* (`vattel-1773`, family V): 12 rows of the Vattel 1773 table that fall on the Dialogue's pages, turned round (*Le droit des gens*, end of 1757, precedes the Dialogue); 9 match after the second reading. Vattel 1773's sections now list the Dialogue under "reused in".
- Divergences: 17 more (Dissertation 8, Dialogue 9; severity 3: 3), screened on the source sections the reuse rows point to and kept by a second reader.
- Translations of 14 Latin passages (g6–g19): Cicero, Justinian, the Digest, Pliny, the Horace verses Wolff quotes, Montaigne's Latin.
- Unit labels name the piece: Essai § 13, Diss. § 5, Dial. p. 27. Go-to box: "13", "Diss. 5", "Dial. 27".

## 1.2 (2026-11-22)

- New layer `divergences`: 43 places where a source answers the question of a section and Vattel answers it differently (36 diverges, 7 partly; severity 3: 17, 2: 23, 1: 3), in 24 sections. By author: Barbeyrac 18 (his *Réflexions*, his notes to Pufendorf and Grotius, his preface to Pufendorf), Burlamaqui 8, Pufendorf 8, Wolff 5, Grotius 4. Claude Opus screened 614 pairs of an Essai section and a source section; a second reader kept 60 of the 67 flagged pairs; a third merged 17 notes that repeated another. Machine judgements, not checked by hand (`audit/README.md`).
- A divergence note can name its author where it is not the text's author (`author`: Leibniz, Barbeyrac).

## 1.1 (2026-11-20)

- Text checked against a second copy, Zentralbibliothek Zürich 25.933 (e-rara): 20 misreadings corrected in `texts/vattel-loisir-1747/LOI47.json` (1.9 per 1,000 words), among them "obéïr", "vûe", "„„Pourquoi" and the three words under the ink blot on p. 46.
- Page breaks keep the space between the words around them (33 places read "derégler", "estune"); a word split over a page is joined. The offsets of 242 rows, 29 attributions and the English sentence spans moved with the text.
- The contents list shows every paragraph with its first words (`railUnits`).
- Two more Wolff texts, transcribed for this edition (`texts/wolff-theologia-naturalis-1739/`, `texts/wolff-discursus-praeliminaris-1740/`), read with every section by Claude Opus: *Theologia naturalis* I §§ 948–1006, 49 rows (22 match); *Discursus praeliminaris*, 25 rows (6 match). Vattel's definition of obligation (§§ 11–18, 37–39) follows *Theologia naturalis* § 973; § 17 translates and cites § 950; note (a) to § 16 translates § 951. Essai §§ 3–4 render the *Discursus* §§ 68 and 62.
- A second reader read the 135 possible rows: 54 right (now match), 76 weak, 5 wrong (now rejected); 9 labels changed (`audit/README.md`).
- New layer `glosses`: English translations of 5 Latin passages (Cicero, Horace).
- Match rows: 170 → 252.

## 1.0 (2026-11-20)

- First version. Vattel, *Essai sur le fondement du droit naturel, et sur le premier principe de l'obligation où se trouvent tous les hommes, d'en observer les loix*, from *Le loisir philosophique* (Dresde: Walther, 1747), pp. 3–70: a vision transcription of the Google Books scan of the BCU Lausanne copy (`texts/vattel-loisir-1747/`). Units E.0 (title) and E.1–E.41 by the printed paragraph numbers; the print has no 28 and no 32.
- Title page of *Le loisir philosophique*.
- English: T. J. Hochstrasser's translation (Liberty Fund, 2008), aligned by sentence. It follows the 1863 reprint, which numbers 41 paragraphs: its § XXVIII is the second half of 1747 § 27, its § XXXII the second half of § 31. 158 translation flags (Claude Opus): 58 mistranslation, 52 terminology, 32 shift, 9 omission, 4 false friend, 3 addition; 13 change the doctrine or an argument.
- Reuse: Claude Opus read each section with its sources and wrote 333 rows: Wolff, *Philosophia practica universalis* I (88; transcribed for this edition, `texts/wolff-philosophia-practica-1738/`), Barbeyrac's *Devoirs* with Leibniz's *Jugement d'un anonyme* and Barbeyrac's *Réflexions* (83), Burlamaqui 1747 (68, linked to the burlamaqui-1747 edition), Barbeyrac's Pufendorf (54) and Grotius (40). 65 rows carry `attributed`: Vattel names the source.
- A second reader (Claude Opus) read every match row: 170 of 198 right, 28 weak (now possible), none wrong; 7 labels changed (`audit/README.md`).
