# Plan: Culverwell, *An Elegant and Learned Discourse of the Light of Nature* (London 1652)

Rank 15 of `docs/NLEC_PLAN.md`, series no. 1. Edition id `culverwell-light-of-nature-1652`, siglum LN52.

## Step 0: the base (2026-12-19)

Choice: the first edition, London: T.R. and E.M. for John Rothwell, 1652 (Wing C7569), published after Culverwell's death by William Dillingham. The lectures were given at Emmanuel College, Cambridge, in 1645–46.

- Liberty Fund prints the text of Robert A. Greene and Hugh MacCallum (Toronto 1971; Liberty Fund 2001), whose copy text is the edition of 1652. It prints the Discourse with its front matter: the dedication to Anthony Tuckney, "To the Reader" and "Courteous Reader". The other treatises of the 1652 volume are not in it.
- The text: the EEBO-TCP keyed text of the 1652 print, TCP A35416 (Phase I, 2007; CC0), from the Huntington Library copy (EEBO image set 50910). `texts/culverwell-light-of-nature-1652/A35416.xml`, from github.com/textcreationpartnership/A35416. Double-keyed; no new transcription.
- What the TCP text lacks: every word in Greek or Hebrew (`<gap reason="foreign">`, 586 in the Discourse and its front matter) and 65 places the keyers could not read (`<gap reason="illegible">`, mostly one letter). They are read from the scans of the 1652 print (step 1).
- Later editions: London 1654 ("the second edition", archive.org elegantlearneddi00culv_0, gpl_1812459), 1661, 1669 (anelegantandlea00culvgoog); Edinburgh 1857, ed. John Brown (cu31924029077323). None is needed for the text.
- Scope: what Liberty Fund prints, no more.

## Witnesses

- Base text: TCP A35416.
- Scans: archive.org [bim_early-english-books-1641-1700_an-elegant-and-learned-d_culverwell-nathaniel_1652](https://archive.org/details/bim_early-english-books-1641-1700_an-elegant-and-learned-d_culverwell-nathaniel_1652), 445 images of the EEBO microfilm, one page each, 4240 × 5808 px, 1-bit. Image n = TCP page − 1 for the whole Discourse (`work/culverwell/pagemap.json`, `tools/transcription/culverwell_map.py`).
- Printed pages: the TCP `<pb n>`; front matter unnumbered.

## The selection

| Part | TCP pages | Printed pages |
|---|---|---|
| Title page | 0 | |
| Dedication to Anthony Tuckney and the Fellows of Emmanuel (Dillingham) | 1–4 | |
| To the Reader (Dillingham) | 5–9 | |
| Courteous Reader (Richard Culverwell) | 13–14 | |
| A Discourse of the Light of Nature, chapters I–XVIII | 15–231 | 1–215 |

Left out: the contents and the errata (the errata are applied to the reading text and listed in the changelog), the other treatises of the volume (*The Schism*, *The Act of Oblivion*, *The Child's Return*, *The Panting Soul*, *Mount Ebal*, *The White Stone*, *Spiritual Opticks*, *The Worth of Souls*), Greene and MacCallum's introduction and notes.

## Units (to settle at step 2)

- `Tit`, `Ded.n`, `Rdr.n` (To the Reader), `CR.n` (Courteous Reader), and `III.4` = chapter III, paragraph 4. Paragraphs as the print sets them. Margins: the 29 side notes.
- Reading text: the TCP text; long s as s; line-end hyphens joined; spelling, italics and punctuation as printed; the errata applied.

## Layers and sources (to settle at steps 2–4)

- No translation: the text is English. Glosses: English translations of the Latin, Greek and Hebrew passages.
- Sources in the collection: Suárez, *De legibus* (Culverwell's chapters on law follow it closely), Aquinas, *Summa theologiae* I–II qq. 90–97, Grotius 1646, Cicero, Seneca, the Digest. The Latin he quotes can be matched by shared words; his English paraphrase of Suárez needs a reading across the two languages.

## Checklist

- [x] 0. Witness: base text, scans, scope
- [ ] 1. Gaps: Greek, Hebrew and illegible letters read from the scans; second reading
- [ ] 2. Units, ids; glosses
- [ ] 3. Sources
- [ ] 4. Reuse passes
- [ ] 5. Divergences
- [ ] 6. Incoming links
- [ ] 7. Build; checks; changelog
- [ ] Cost
