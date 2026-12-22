# Plan: Bayle, *Commentaire philosophique sur ces paroles de Jésus-Christ, Contrain-les d'entrer* (1686–1688)

Rank 24 of `docs/NLEC_PLAN.md`, series no. 15. Liberty Fund prints: Pierre Bayle, *A Philosophical Commentary on These Words of the Gospel, Luke 14.23, "Compel Them to Come In, That My House May Be Full"*, ed. John Kilcullen and Chandran Kukathas (Indianapolis: Liberty Fund, 2005). It reprints the English translation of London 1708 (Online Library of Liberty, title 163): the English publisher's advertisement, the contents of the whole work, the Preliminary Discourse, Parts I–III and "The Fourth Part, or Supplement". One edition of the collection, `bayle-commentaire-1686`, in four volumes:

| Siglum | Volume | Imprint | Copy | Scans |
|---|---|---|---|---|
| BAY86A | Tome I: the publisher to the reader; the *Discours préliminaire*; the table; Part I (chapters I–X, pp. 1–192) | "Cantorbery: Thomas Litwel" [Amsterdam: Wolfgang], 1686 | Toronto, Kelly Library, archive.org `commentairephilo01bayl` | 3–296 |
| BAY86B | Tome II: Part II (chapters I–XI, pp. 193–584) | the same, 1686 | `commentairephilo02bayl` | 7–404 |
| BAY87 | Part III: the author's letter to his publisher; the preface; the commentary on Augustine's letters (40 extracts, each with a "Réponse"); the table | the same, 1687 | `commentairephilo03bayl` | 7–280 |
| BAY88 | *Suplément du Commentaire philosophique*: the preface; the table of chapters and articles; chapters I–XXXI; the errata | "Hambourg: Thomas Litwel" [Amsterdam], 1688 | `suplementducomme00bayl` | 5–472 |

Scan = the item's page image n + 1. archive.org's OCR of these items has one leaf more at the start: OCR page = scan + 1.

## Step 0: the base (2026-12-22)

Candidates:
- The first editions, 1686 (Parts I–II, 2 vols), 1687 (Part III) and 1688 (the *Supplément*), under false imprints. Bayle saw them through the press from Rotterdam. The Toronto copies of all four volumes are on archive.org (clear scans, tight gutters; the *Supplément* has "very tight margins"). A second copy of the two volumes of 1686 is in Early English Books (`bim_early-english-books-1641-1700_commentaire-philosophiqu_bayle-pierre_1686`, 695 images, microfilm, stained).
- *Commentaire philosophique ... ou Traité de la tolérance universelle*, "nouvelle édition" (Rotterdam 1713, 2 vols; Rome copies `bub_gb_E1cCm1pvqfIC`, `bub_gb_dhg__JPlTH8C`). Posthumous (Bayle died in 1706). It adds a publisher's foreword and *Ce que c'est que la France toute catholique*.
- *Œuvres diverses*, tome II (The Hague 1727). Posthumous. The scholarly citation (OD II), reprinted in facsimile by Labrousse (Olms 1965).

Base: the first editions. They are the text Bayle printed, complete for the scope, and the copy the English of 1708 translates. The posthumous editions add nothing of Bayle's. The EEBO copy and the edition of 1713 are witnesses for letters lost in the gutter. The Toronto tome I repeats pp. 26–27 and lacks pp. 28–29: these come from the EEBO copy (images 132–133). Gutter letters on BAY88 scans 146 and 438 and two stained words on BAY86B scan 71 come from the edition of 1713.

## English

The Online Library of Liberty XML of title 163 (`Bayle_1302.xml`, from `oll-resources.s3.us-east-2.amazonaws.com/oll3/store/titles/163/`), saved in `work/bayle/oll/`. The introduction, the note on the translation and the editors' notes are left out. The 1708 translation has the advertisement of the English publisher, which has no French, and lacks the French tables except as its own contents.

## Pipeline

- Images: `tools/transcription/fetch_pages.py <item> <siglum> <first> <last>` into `work/scans/img/<siglum>/`.
- Transcription: Claude Sonnet by `tools/transcription/TRANSCRIBE_PROMPT_BAY.md`, a pilot, then batches. QC against archive.org's OCR; a second reading by Claude Opus.
- Units: the publisher's note (Lib), the *Discours préliminaire* (Disc), Part I and Part II by chapter and paragraph (I.3.2), Part III by Augustine's extract and its answer (III.12.1), the *Supplément* by chapter (IV.5.2, as the English calls it the fourth part), the prefaces and tables.

## Checklist

- [x] 0. Witness: base print, scans, page count, Liberty Fund's copy text
- [x] 1. Transcription and second reader; QC report (`texts/bayle-commentaire-1686/README.md`)
- [x] 2. Units, ids, title pages; English layer (`tools/transcription/bay_data.py`, `bay_edition.py`, `tools/convert_bayle.py`, `en_align_bay.py`)
- [x] 3. Sources: none in the collection. Bayle's sources are Augustine's letters, the Fathers and the controversy of the 1680s (Maimbourg, Arnauld, the *Conformité de la conduite de l'Église de France*); the collection holds none of them.
- [x] 4. Reuse passes; incoming links (`tools/transcription/bay_reuse.py`): content-word 5-grams of every unit against every edition and the French corpora of Barbeyrac (GRO24, PUF34, DEV56). 16 candidates, read by Claude Opus. Kept: Barbeyrac's preface to Pufendorf quotes the Suplément twice (IV.29.9, IV.29.10), his note to Grotius II.20.50 once (IV.30.2); Bayle shares Jerome on Daniel 6 with Grotius II.20.51 (possible). Dropped: verses and sayings both quote from a common source (Virgil, Terence, Publilius Syrus, Montaigne, Acts 5.29, the golden rule, Augustine's letters in Bellarmine). Barbeyrac's texts are later: the tables are `derivative` and carry a `dating` header.
- [x] 5. Divergences: none. No source of the collection gives a passage Bayle paraphrases.
- [x] 6. Glosses: none. The English layer translates Bayle's Latin and Greek quotations.
- [x] 7. Changelog, catalogue, checks, PR

## Notes

- Spacing: the print sets a space before most punctuation and none after some commas; the reading text makes it regular (`reading()` in `bay_data.py`). The transcription keeps the print's spacing.
- Accents: the second reader changed accents against the first reading; a vote against archive.org's OCR (`tools/transcription/bay_accent_vote.py`) kept a change only where the OCR does not side with the first reading.
- Misprints kept in the transcription and corrected in the units: the page numbers 108 for 208 (tome II) and 64 for 164 (Suplément); Part III's extract XXIV is printed XXVI (scan 172) and keeps its place in the sequence.
- Open: BAY87 scan 144 has a note with no call (it goes with III.20.1); the Greek on BAY86A scan 50 and BAY86B scan 379 is read from worn type.
