# Plan: Sidney, *Discourses Concerning Government* (London 1698)

Not in `docs/nlec-titles.json`. Liberty Fund prints: Algernon Sidney, *Discourses Concerning Government*, ed. Thomas G. West (Indianapolis: Liberty Fund, 1990; revised 1996), Online Library of Liberty title 223. West's text follows the first edition, London 1698. The edition holds the work's own text: the title page, the editor's preface and Sidney's three chapters with his notes. West's foreword, editor's note, notes, translations of the quotations, bibliography and index are left out.

## Step 0: the base (2026-12-29)

Editions: London 1698 (the first, "Published from an Original Manuscript of the Author"); London 1704 ("The Second Edition carefully corrected", with the paper Sidney gave the sheriffs and an alphabetical table); London 1751; the Hollis edition, London 1763. Sidney wrote the book about 1681–1683 and died in 1683.

Options:

1. West's text in the Online Library of Liberty XML (`Sidney_0019.xml`). Not chosen. West modernizes the spelling and some forms (bin to been 891 times, dos to does 168, judg to judge 95, antient to ancient 76), the capitals, the names (Cesar to Caesar) and the possessives, and gives no page breaks of 1698. Word by word against the keyed text of 1698 it differs at 3,868 places (1,001 different pairs).
2. The EEBO-TCP keyed text of the 1698 print (TCP A60214, Phase 1, CC0; Wing S3761, ESTC R11837; the Huntington Library copy, EEBO image set 50815). Chosen (approved by the coordinator, 2026-12-29). It keys the print as printed, with its page breaks, notes and errata. Its slips (long s keyed as f, "sor" for "for") are found by collation with two witnesses and read on the page images.
3. The ECCO-TCP keyed text of 1704 (K090734.000). Not chosen: a later edition, respelt by its editor (below).

Credit: the base text is EEBO-TCP's (Text Creation Partnership, CC0). The page images are the EEBO film on archive.org, `bim_early-english-books-1641-1700_discourses-concerning-go_sidney-algernon_1698` (page links).

Left out of the text (coordinator, 2026-12-29): the passage from the record of Sidney's trial that West prints after the notice "[The rest of this Chapter is wanting in the Original Manuscript.]" at the end of chapter II. It is not in the 1698 print; West added it. Kept: Toland's preface (the editor's; usually taken to be John Toland's), as a division Pref, since it is part of the 1698 print.

## Witnesses

- Base: TCP A60214 (`work/sidney/tcp1698/A60214.xml`, from `raw.githubusercontent.com/textcreationpartnership/A60214`).
- Check witnesses: West's text (OLL title 223, `work/sidney/oll/Sidney_0019.xml` and the PDF, from the OLL bucket `oll3/store/titles/223/`); the djvu OCR of the archive.org film of 1698 (`work/sidney/ia1698/`).
- Later editions, for the changes layer: the ECCO-TCP keyed text of 1704 (K090734.000, CC0, `work/sidney/tcp1704/`); the OCR of the ECCO film of the Hollis edition, 1763 (`bim_eighteenth-century_discourses-concerning-go_sidney-algernon_1763`, `work/sidney/ia1763/`).
- The film: leaf = page + 1 for pp. 3–462 (459 leaves checked); leaf 0 the title page, leaf 1 blank, leaves 2–3 the preface (two unnumbered pages, counted [1] and [2]), leaves 464–468 the Table and the errata. The filmed copy has the errata corrected in ink in the text (pp. 77, 197, 282, 418 seen) and struck through on the errata leaf.

## Units

- The title page (Tit), the preface (Pref, by paragraph), chapters I–III by section (98 sections) and by paragraph: ids `<chapter>.<section>.<n>` (II.12.3). A paragraph under 300 characters joins the next in its section; the last of a section joins the one before. The numbered points of a section ("1.", "2." ...) are paragraphs and join in the same way.
- Section titles as the print gives them ("Sect. II. The common Notions of Liberty are not from School Divines, but from Nature.").
- Section I.15 has no heading in the print. The print ends I.14 with the notice "[In this place two Pages are wanting in the Original Manuscript.]" and goes on "—degenerated from that Reason which distinguisheth men from beasts". The marginal heads of the next pages read "Sect. 15." (p. 35, seen on the film). The edition begins I.15 there and gives the notice to I.14; its title says that the heading is wanting. The 1698 Table also skips Sect. 15 of chapter I.
- Two other notices of the print stay in place: "[In this place two Pages are wanting ...]" in II.3, and "[The rest of this Chapter is wanting in the Original Manuscript.]" at the end of chapter II. "THE END." is the last line of III.46.
- Verse quotations and the items of a list stay in their unit, each line a paragraph start.
- 759 units: Tit 1, Pref 6, I 100, II 316, III 336. 358 notes: 229 marginal notes without a mark ("marg.", as in the Grotius edition) and 129 notes with the print's marks (\*, †, ||, ||||, ††, [\*], [†]), marginal or at the foot. A note in a section heading goes to the section's first unit.
- Pages: 406 page breaks inside units; the title page [i], the preface [1]–[2], pp. 3–462.

## Step 1: extraction (2026-12-29)

`tools/transcription/sid_data.py` reads the TCP XML: `<hi>` as italics (a `<hi>` inside italics is roman); the TCP's line-end hyphens joined (4,286), kept where the TCP has the compound with a hyphen inside a line (4) or West prints it with a hyphen and never joined (8); the Latin abbreviation "q;" (TCP `char:abque`, 26) as printed; the TCP's illegible letters (`<gap>`, 20 in the text) as readings of the page images (layer Corrections, GAPS in `tools/transcription/sid_fixes.py`). A page break inside a divided word is set after the word.

The errata of 1698 (p. [467]) are applied and listed in the layer Corrections (10, ERRATA in `sid_data.py`), each placed on the page and line the erratum names. Two notes: p. 282 "l. 3" names words that stand in l. 5; the last word of the p. 418 erratum is illegible in the TCP and reads "has" on the film.

## Step 2: QC (2026-12-29)

`tools/transcription/sid_qc.py`: three witnesses. Each section of the TCP text is aligned word by word with the same section of West's text (notes with notes; West's square brackets out), and each unit with the OCR of its leaves. Words are compared folded (lower case, long s as s, apostrophes out); punctuation, capitals and italics are not compared. Of 262,776 words: 259,082 agree with West; 2,863 differ from West where the OCR reads as the TCP (West's modernizations); 176 more are pairs seen so three times or more (known modernizations); 160 differ from West where the OCR is nearer the TCP than West (similarity 0.75 or more, OCR noise). Sent to the readers: the words where the TCP disagrees with both witnesses (368), where the OCR does not read the place (44), words not in West where the OCR differs (12), word divisions where West and the OCR agree against the TCP (15), merged into 417 places; the 20 gaps; one place found otherwise ("Potentior a erant", I.5.1). 438 places.

The places are read on crops of the page images (archive.org, 1800 px), the words boxed in red where the OCR placed them: all by Claude Sonnet, and those where West and the OCR do not agree with each other (262, and the gaps) also by Claude Opus. Misprints of the print stay as printed; slips of the TCP are corrected in the reading text and listed in the layer Corrections (type "keying slip").

The title page and the preface, which West does not print, are read whole against the page images by Claude Sonnet and Claude Opus (`tools/transcription/sid_pref.py`).

## Step 3: the readings applied (2026-12-30)

`tools/transcription/sid_qc_resolve.py` turns the readings into FIX and GAPS (`tools/transcription/sid_fixes.py`, read by `sid_data.py`) and lists the doubts (`provenance/open.json`). The rules:

- A place read twice: the reading is taken where Claude Sonnet and Claude Opus agree and at least one is sure. Where they disagree, or both are unsure, the keyed text stays and the place is listed. This is the coordinator's rule for f against long s (2026-12-30), applied to every place.
- A place read once (West and the OCR agree with each other against the TCP): the reading is taken where it is sure; otherwise the keyed text stays and the place is listed.
- A reading that agrees with the keyed text keeps it: "sound" for "found", "Wise" for "Wife", "os" for "of" are misprints of 1698 where the readers saw a long s.
- An italic capital V read as U: the keyed V stays (6 places). The 1698 italic has both forms, and the readers do not tell them apart.
- Ligatures are compared as letters (æ as ae, as the TCP keys them).
- The coordinator's decision: II.5.4 "Is it not more consonant" (the TCP keys "It is not").

Results: 231 keying slips corrected from the QC places, 1 in the preface ("that 'tis"), 3 with gaps (below); 112 places where the readers confirm the keyed text; 59 places kept as keyed and listed: 25 where the readings disagree, 7 where both are unsure, 11 where the only reading is unsure, 13 where the readers confirm the keyed text but are unsure, 3 notes not on the crops (II.21.2 "Tacit. Au.", II.30.5 "Pelit.", III.33.1 "Pat in parem"). Of the 20 gaps: 14 read on the scans (3 sure), 4 not on the readers' crops and supplied from West's text (I.18.9 "Deut. 17", II.28.4 "Paruta" and "Guicciard", III.2.2 "1 Kings 21"; type "letters supplied from the OLL text"), 2 settled with the letters around them (II.20.3 "à quo", no letter printed; II.26.3 "Pope", keyed "Por"). Two gaps of reader stop 1 were bracketed wrongly (the second gap of a note or paragraph showed the first): I.8.6 note "potestas im-patiens" and II.26.3 "is said" were read from the readers' notes on the same crop.

The preface: the print sets the body in italic and the names in roman. The TCP marks the names, the contrasting letter; the edition keeps the TCP's marking, so that the names show in italics. The other differences the readers gave are listed in `provenance/open.json` (one reader, or unsure); the text keeps the keyed reading.

## Changes layer (decision 7): none

Compared (`tools/transcription/sid_collate.py`): 1698 against the ECCO-TCP text of 1704, word by word by section; each change of 1704 looked up in the OCR of 1763. 7,632 differences of spelling (the 1704 editor's: 'em for them, thro, has for hath, dos for doth, -y'd, -st), 245 of word division; 1,551 other word differences, most of them notes set at other places, section heads, the gaps and slips of either keyed text, and small editorial changes (upon to on, is to are, a word dropped or added, Scripture references added in the margin). 1763 reads with 1698 at 617 of these places, with 1704 at 157, and is not read at 777.

No layer. Sidney died in 1683, and neither later edition is from his papers: 1704 is "carefully corrected" by its editor, and 1763 reprints the text with the preface "to the first edition". West follows 1698, the base. Neither is an important edition under decision 7.

## Reuse and citations

`tools/transcription/sid_reuse.py`: content-word 4-grams against every edition of the collection with a text (Filmer's *Patriarcha* of 1680, Tyrrell's *Patriarcha non Monarcha* of 1681 and Locke's *Two Treatises* in the edition of 1764 among them), Filmer's other tracts in the volume of 1679 (`texts/filmer-tracts-1679`, a page and the next), the sections of Hooker's *Laws of Ecclesiastical Polity* in the collection (`texts/hooker-laws-1888`), the Latin of Cicero and Seneca, Justinian, and the French corpora GRO24, PUF34, DEV56. Filmer's two texts are screened against every Sidney unit; any other text, against the three units that share most with it. 351 candidates: *Patriarcha* 131, Tyrrell 58, Locke 42, Filmer's tracts 22, Millar 27, Kames 12, Thomasius 9, Grotius 7, Hooker 6, Cicero and Seneca 5, De Lolme 5, Hutcheson's *System* 5, others 22. Each candidate is judged by Claude Opus (quotation, borrowing, shared, phrase, noise). Tyrrell and Locke answer Filmer and quote him; their candidates are mostly Filmer's words.

Not in the collection: Livy, whom Sidney quotes most, and Tacitus beyond the *Germania* and *Annals* I (`tacitus-latin`, not screened).

The rows (`sid_reuse.py write`, 2026-12-30): each candidate judged quotation or borrowing, carried to the whole quotation where the reader gave its first and last words. *Patriarcha* 122 (120 quotations, 2 borrowings), Filmer's tracts 1 (*Observations upon Aristotles Politiques*, p. 4), Hooker 6 (I.10.4–8, II.6.4), Grotius 2, Seneca 3, Cicero 1. "Salus populi suprema Lex" (III.7.9) is a common maxim, not a quotation of Cicero (coordinator, 2026-12-30). Tyrrell: 45 candidates shared, none a quotation or borrowing; Sidney and Tyrrell quote Filmer independently (coordinator, 2026-12-30). Locke: 29 shared, 13 phrases.

Citation rows (`tools/transcription/sid_cite.py`): the places of Grotius's *De iure belli ac pacis* that Sidney names and gives in Latin or English (9 not found by the screen). His notes give the book only, often the wrong one; the sections were found by his words. Read by Claude Sonnet: 6 rows (`passes/additions.json`, step C); 3 rejected (the words are not in the section named). The other place Sidney names in a text of the collection is Hooker, *Eccl. Pol.* I.10 (II.6.4, note), which the screen finds (six candidates).

## Divergences

`tools/transcription/sid_div.py`, on the model of the Culverwell edition: no separate screen. Pairs: each Sidney section and each unit of *Patriarcha* that share wording (70); each place of Grotius Sidney quotes or names (16); each Sidney section and each page of Filmer's tracts that share wording (20); each unit naming Bellarmine, with *De laicis* III.6 (10), and Suárez, with *De legibus* III.2 (5), the chapters Filmer quotes. 121 pairs, judged by Claude Opus. A pair with Filmer whose shared wording the reuse readers judged a phrase or noise is dropped.

Written (`sid_div.py write`, 2026-12-30): 75 items, *Patriarcha* 59, Filmer's tracts 9, Grotius 3, Bellarmine 3, Suárez 1; 63 diverges, 12 partly. D026 and D027 rest on the same passage of I.20.6 (the fifth commandment, against pp. 264–265 and 274 of the *Anarchy*) and are one item (coordinator, 2026-12-30). 41 pairs rejected, 4 dropped with their reuse candidates. The 4 items kept at confidence 0.5, the lowest kept, are listed in `provenance/open.json` (`divergences`).

Bellarmine: the ten pairs of stop 1 were given unit III.6 of the `bellarmine-de-laicis-1620` edition, a paragraph of chapter III (whether Christians may hold office), not chapter VI, Bellarmine's book III chapter 6 on political power, which Filmer quotes. All ten were rejected on that passage and none is written. The pairs were made again with chapter VI, given once at the head of the batch (`sid_div.py verify_lai`: `work/sidney/div/in/v17.txt`), and read by Claude Opus (2026-12-30): 3 kept, all partly, 7 rejected. Kept: I.6.2 and I.10.1 against VI.4 (the commonwealth cannot exercise political power by itself and must transfer it), II.5.1 against VI.2 (the power is of natural law and does not depend on consent; confidence 0.5). Rejected: I.2.5, I.2.6, I.6.1, I.6.3 and I.6.4, where Sidney agrees with Bellarmine against Filmer; I.5.4, where he comments on Filmer's use of him; II.1.1, where he declines to rely on him. The readers' Latin has ã, ẽ and æ as precomposed letters; the passages are normalized to NFC before they are found (the edition's text is NFC).

## Glosses

`tools/transcription/sys_gloss.py` finds the Latin; `tools/transcription/sid_gloss_prep.py` joins runs, carries each to its italic stretch, and adds the Spanish (Las Casas, I.16.8 note), Italian (Machiavelli, II.11.1) and French (8). 352 runs, translated by Claude Sonnet (GLOSS_PROMPT_SID.md). `tools/transcription/sid_gloss_merge.py` places them in the corrected text: 304 glosses (Latin 293, French 8, Spanish 2, Italian 1); 48 runs the reader marked as names, titles or English. Eight translations took in words after the run (r13, r183, r189, r202, r298, r307, r309, r315); they are cut back to the run, with a word the sense needs in square brackets (coordinator, 2026-12-30, for r183, r189, r202; the same for the other five).
