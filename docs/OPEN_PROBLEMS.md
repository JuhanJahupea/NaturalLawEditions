# Open problems

Cases left open when an edition was finished. None has been worked on since. Newest first.

## Pufendorf, *De jure naturae et gentium* (rank 42, version 1.5, 2026-12-31)

- (Closed 2026-12-28, version 1.3) The English layer's Latin spans were carried over the slips by script. I.3.11, IV.8.11 and V.4.7 are now split afresh on the corrected Latin and aligned again; 13 flags were carried to their new groups by their quotes. Every flag quotes Latin that stands in its pair.
- Frankfurt 1694 is not checked. Simons calls it revised by the author. No scan is reachable here.
- (2026-12-28, version 1.3) The 1684 changes are a variants layer (`layers/additions-1684.json`, 1,561 items), found by a collation with the OCR of Lund 1672 (`tools/transcription/djn_1672.py`). The untuned error is 12% (35 of 40 right in a fresh sample read on the 1672 images). The 1672 wording is given only at the 68 places where the filter found real Latin in the 1672 OCR, read by Claude Sonnet and Claude Opus. Not compared: rewordings of a single word, the 768 places where 1688 has Greek, the 115 places at chapter headings and the 1672 chapter summaries; elsewhere a recast sentence shows only in part. II.4.3 and II.4.16 (5 places) were not seen on the 1672 page.
- 15 marks of doubt remain (version 1.3: II.5.18 and III.6.11 settled on the images beside Lund 1672 and Frankfurt 1706): I.4.2, II.3.3 (two), II.3.7, II.5.17, III.1.7, III.5.8, III.7.3, IV.2.5 (two), IV.8.11, IV.9.7, V.7.9, VI.1.30, VIII.10.8. The 1688 print does not show the figure; the readings of 1672 and 1706 are listed in the edition's PLAN.md (Version 1.3).
- Readings applied with a doubt, read again on the images (version 1.3): I.2.4 "ταῖς" (as 1672 and 1706; the 1688 mark cannot be told from τῶν), IV.1.13 "πλεονεξίας" (as 1672; 1688 may print πλεονεξία,), IV.6.13 "l. 2." and V.13.9 "1585" stay as applied: the images cannot tell. The other six stand as read. VIII.5.1 now reads "transmitterè", with the grave the print sets.
- (Closed 2026-12-28, version 1.3) The 14 στ ligatures were read again at full size beside 1672 and 1706 (Claude Opus): all are στ. IV.2.2 now reads "προστάττετε" and VIII.9.3 "προστάγματα".
- (2026-12-24, version 1.1) The tables of other editions on Barbeyrac's French now also link 3,388 rows to the Latin § (`tools/transcription/djn_map.py`, `tools/link_editions.py --to pufendorf-barbeyrac-1734`). Rows on Barbeyrac's chapter titles (5) have no link: the locus names no §. Burlamaqui 1747 row 3571 stands on a heading unit (P2.12.0) and has none: `tools/check_links.js` counts heading units as not shown, while the viewer now shows a heading that has content.
- (Closed 2026-12-28, version 1.3) Kennett follows Barbeyrac's order in VI.2 (his §§ X, XI, XII are Latin §§ 11, 12, 10). Each Latin § now stands with the English that translates it; the new pairs were flagged and read twice (16 read, 7 kept, 5 revised, 4 dropped). In III.6, VIII.6 and VIII.7 Kennett follows the Latin (checked by content).
- (2026-12-24) The viewer now shows heading units that have content: Kennett's chapter titles in the English focus, and his CONTENTS in the heading's panel.
- 2,069 translation flags, read twice (Claude Sonnet, then Claude Opus, 2026-12-24): 1,298 kept, 440 revised, 331 dropped. The two of severity 0 were dropped. With the VI.2 pairs (version 1.3) the layer has 1,746 flags.
- Kennett's footnote calls and notes are paired per page. The 11 pages where the pairing failed were read on the images (Claude Opus, version 1.3): 2 notes have no call in the print (IV.1.10, p. 325; V.7.4, p. 511) and 2 calls have no note on the page (I.5.7, p. 46; I.6.4, p. 58) (`provenance/english_kennett.json`).

## Hutcheson, *Correspondence and Occasional Writings* (rank 41; four editions, version 1.0, 2026-12-23)

- Liberty Fund's table of contents and its copy texts are unknown. Its text is not on the Online Library of Liberty, and its book page and catalogue PDFs did not give the contents. The four editions are built from the 18th-century prints without reference to Liberty Fund's text. The volume's private letters, its other *London Journal* letters and its two French letters have no edition here.
- The *Dublin Weekly Journal* copy (Oxford, Google scan) has whited-out patches round the initials and a blank block on p. 179. The journal's lost words are counted (96 places) and give no reading in the variants layer.
- Misprints of the prints are kept as printed ("Laughter" for "Laugher", "it would it be", "Preception", "were to to be", "at last ninety-nine", "this Pow-/is", "cal-" with the rest of "called" lost). The list is in the plan, Step 7. The line between a misprint and a slip of the transcription was drawn on the page images.
- The Glasgow prints of 1750 and 1772 and the London print of 1774 served only as OCR check texts. Their readings are not recorded.
- The Mandeville screen also takes the page after each cited page. Those pages are archive.org's uncorrected OCR; no row stands on one. The 31 cited leaves were read on the images (`hutcheson-fable-1729` 1.1, 2026-12-24).
- In the Burnet letters' table to itself, each row's family names the writer of the earlier letter. The link button shows the edition's short name, "Hutcheson and Burnet", for every row.
- The 26 glosses were not checked by hand. Six sources abbreviated in the text ("HOR.", "JUV.") were put back after the merge by `hoc_gloss.py`.
- `tools/link_editions.py` was not run.

## Suárez, *De legibus* 1612, *Defensio fidei* 1613, *De triplici virtute* 1621 (versions 1.3, 1.4, 2026-12-24; 1.5, 2026-12-31)

- The English layer is the Carnegie translation (1944) as Liberty Fund prints it (OLL XML, ed. Pink 2015, with his silent corrections). The Lyon print of *De triplici virtute* is the Latin base; Carnegie translated the Coimbra print of the same year. A difference between the two prints can show as a translation flag.
- The alignment is by machine. 30 groups drawn at random were right. *De legibus* II.6.19–24 and II.14.18–19, where Carnegie divides and joins §§, are aligned across each run. Lect.3 of *De triplici virtute* has no English: the translation leaves it out.
- 306 translation flags, read twice (Claude Sonnet, then Claude Opus, 2026-12-24): 239 kept, 49 revised, 18 dropped. 288 remain, 12 of them of severity 3. The 15 of severity 3 of the first reading were checked against the alignment. They include English that reverses the Latin: *De legibus* VII.4.7 (the negation lost), VII.18.18 ("when the prince has no knowledge" for "quando scientia principis interuenit"), *Defensio fidei* III.23.9 (the Pope deprived, not the king). The dateline of the *Defensio* dedication (Ded.2: Latin 1612, English 1613) is flagged, now at severity 1, and left as printed.
- The words the translators supply stay in their square brackets (1,502 + 157 + 354). Their references, corrections of references and notes are left out.
- Units with n "0" in a section (XIII.4.0, XIII.6.0) are cited "sect. 4, § 0" and labelled "XIII.4 § 0": the division's `unitLabel` and `cite` have no form for text before § 1.
- Transcription: the flags quote two word breaks left in the Latin, "consuetu dini" (*De legibus* VII.4.7) and "RegioDo minio" (*Defensio fidei* III.23.9). Others of the kind may remain.

## Pufendorf, *Jus feciale divinum* 1695 (version 1.3, 2026-12-30)

- The English layer is Dorrington's translation (1703) as Liberty Fund prints it (OLL XML). No keyed text of Dorrington exists. The XML was checked against a Tesseract OCR of the ECCO film, not against a transcription. 8 slips were set right on the images. About 1,200 single-reading OCR differences (inserts, deletes, near-identical words) were not read, so one-letter and punctuation slips may remain. Liberty Fund's silent changes of Bible references, § labels and capitals stay.
- The 1703 page breaks are placed from the OCR of the first lines of each page. 82 of 365 were read on the images: 76 exact, 6 one word off. The print misnumbers p. 255 (245), p. 308 (208) and pp. 338–351 (the inner forme of the sheet pp. 337–352, one too low). The English page markers take digits only, so the layer counts the pages in order and the misprints are listed in `provenance/english_dorrington.json`. Leaf 221 (p. 202) may print "203".
- Lect and Tit have no English. Dorrington's Advertisement is his own address to the reader, not a translation of Lect, and stays outside the layer (in `work/jus_feciale_en/english.json`).
- The alignment is by machine. Dorrington leaves out clauses and lists of Bible references (S.37, S.41, S.46, S.77, Epitome entries 17, 22, 51, 70); their Latin has no English.
- 279 translation flags, read twice (Claude Sonnet, then Claude Opus, 2026-12-24): 163 kept, 71 revised, 45 dropped. 234 remain. The 38 omission flags and the 27 of severity 3 of the first reading were checked against the alignment; 35 omission flags and 16 of severity 3 remain. Three flags of severity 3 mark English that reverses the Latin (S.54, S.77, S.79). The 1703 print has the same words.

## Mackintosh, *Vindiciae Gallicae* 1791, *Letter to Pitt* 1792, *Discourse* 1799, *State of France* 1815 (versions 1.2, 1.1, 1.3 and 1.1, 2026-12-30)

- One Liberty Fund volume is four editions, one per writing (reasons in `editions/mackintosh-vindiciae-1791/provenance/PLAN.md`). Winch's introduction and chronologies, which tie the four together, are not in the collection.
- The Discourse is the second edition (1799), not the text Liberty Fund prints: that is the *Miscellaneous Works* (1846), revised by Mackintosh's son. The layer "1846 Works" gives the son's changes: 114 items, from Winch's keyed text checked on the OCR of 1846, with the places the OCR does not settle and a sample read by Claude Opus. The layer "1800 edition" gives the third edition as read on its one copy, the ECCO film: 190 changes of wording and 17 additions. Unsure: three marks in the Greek of note 23 (a comma after "ουν", the grave of "τὼν", a stray mark between "αυτην" and "ακριβειαν"), read as the layer has them by Claude Opus, who was not sure.
- The Discourse text is the keyed reprint of 1828, corrected to 1799 where both copies agree against it. A difference that both OCRs miss stays. The 1846 collation found one (D.13, "learning in this progress"), now corrected. "id que" (D.4 note) is kept as two words: the print breaks the line between them with no hyphen. D.24 reads "adulter.1 Serm. iii. 105."; the "1" may be a slip of the transcription, not checked.
- The Letter has one copy (the ECCO film). Where neither OCR of it reads the text (75 places), the page images were read. A word read by one OCR only (593) was not.
- The Vindiciae keeps the print's misprints ("Tune" for "Tunc", "accibior", "adiisque", "loftly", "specula-lation", "tous le sentiments", "pours") and its page reference "Id. p. 295" for Burke's p. 195 (S4.31 note); the reuse row has p. 195. The line between a misprint of the print and a slip of the XML is a judgement. The paragraph break inside the third note to S6.8 cannot be shown: a note is one paragraph in the format.
- The State of France takes the title the Works give it. The layer "1846 Works" (44 items) gives the son's cuts and changes. "pains-taking" and "poor-rates" occur only divided at a page or line end, so their hyphens are a judgement.
- The 1846 layers compare wording only: spelling, word division, capitals, punctuation, accents, italics and the 1846 editor's notes are not compared. The extracts from the lectures (Lec) are not in the Works.
- The Montesquieu rows give book, chapter and the page of the Geneva text of 1749, which stands in for 1748.
- The 85 glosses were not checked by hand. 11 source labels were dropped by the merge (Vindiciae 4, Discourse 7).
- Writers Mackintosh quotes who are not in the collection: Calonne, Lally-Tolendal, Mounier, Mirabeau, Rousseau's *Contrat social*, Helvétius, Paine, Milton's *Defensio*, Bacon, Lucan. Paine and Burke's *Letter to a Member of the National Assembly* were screened from ECCO-TCP, and no rows were kept.
- The Vindiciae's layer "1st and 2nd editions" (331 items) rests on a collation of two OCRs of each print. Not read: 6 readings the readers could not settle (S1.39 in the 2nd; S1.50, S2.5, S2.7, S3.20 and S5.6 in the 1st) and 1284 places the script took for OCR noise. A sample of 30 such places held 1 change. Capitals, accents, punctuation, italics and word division are not compared. 10 readings with broken, turned or blotted letters are not listed.
- S4.30, the note marked †: all three prints set "Calonne, p. 383." as a note of its own, marked *, at the foot of p. 249. text.json joins it to the note marked †. The variants layer says so. text.json is unchanged. A candidate for a separate note in mvg_data.py.
- The 1st edition's errata (16 entries) are one item of the layer, not applied. Two places are judgements: "Jacobites" (S1.44) is blotted in this copy, and its width fits; "nummis" (S5.20) has a blot over one letter.
- 7 items "dropped in the 3rd edition" are single words that the 3rd lacks and the 1st and 2nd have ("But it may urged", S4.7; "of which he is member", S4.2; also S1.8, S1.61, S2.10, S5.1, S5.28). They may be misprints of the 3rd or slips of Winch's XML. They were not checked on the base film.
- `tools/link_editions.py` was not run.

## Kames, *Principles of Equity* 1778 (version 1.3, 2026-12-30)

- The base is 1778 (Liberty Fund's copy text, Kames's last revision), not 1760 as the plan's row had it. No copy of 1760 was found. 1760 is present only as Lobban's notes and appendix report it. The contents of 1760 have no witness.
- The variants layer has Lobban's 90 items and a collation of the ECCO-TCP keyed text of 1767 (3154 items, 2922 placed). The 1767 order is shown by "moved" items: the longest chain of the units' places, weighted by words; where two passages changed places, the shorter is called moved. Each item was looked up in the OCR of the 1767 and 1778 films. A random sample of 50 read on the 1767 film had no false item (at most about 6 per cent at 95 per cent confidence). Items without 1767 words (notes added, titles, the 47 units not found) were not sampled. 11 units that share only phrases with 1767 count as not found. 1760 is not compared.
- The base text prints £ where the 1778 print has "L." (pounds), at 58 places the collation of 1767 found. text.json is unchanged.
- At 3 places the 1778 print, read on the page images, has the reading of 1767 and Lobban's text differs: "cases" for "case" (I1c3.1.6), an added "a" (I1c3.2a1.4), "far" for "farther" (IIIc4.14). The variants layer marks them (type "this edition, not the 1778 print"). text.json is unchanged; they are candidates for FIX in keq_data.py.
- I1c4.4.5 n0: the collation calls the 1778 note "11th February 1762, Thomson..." a changed form of the 1767 note "December 22. 1739, Campbell contra Campbells". They are two different cases: 1778 replaced the note.
- Lobban's text follows a later printing in many small places. The XML was checked against two OCRs of the 1778 films, and on the page images wherever they differ from it: 130 readings, 46 spellings, 3 misprints and 93 stops of the print restored. Not read: stops that both OCRs misread alike (specks, this fount's full stop), places where the OCRs miss the words, and numerals, which the comparison leaves out (one, "cap. 13", was found by chance). Four stops are not plain on the images and stay as Lobban has them. A slip that both OCRs miss stays.
- The Sketches table shows the Sketches of 1788 as the source of the Discourse of 1767. The Discourse is the earlier text; Kames put it into the Sketches of 1774. The table's `dating` header says so. The Essays, Elements and Law-Tracts tables carry the same kind of header: the collection holds later editions of those books, and wording added after 1778 cannot be told apart in the rows.
- The 410 glosses were not checked by hand. Five source labels were dropped by the merge.
- The writers Kames cites most (Stair, Dirleton, Fountainhall, Voet, Bacon, the English reports) are not in the collection.
- `tools/link_editions.py` was not run.

## Kames, *Sketches of the History of Man* 1788 (version 1.4, 2026-12-31)

- (Closed 2026-12-31, version 1.4.) Two citation rows of 1.3 (9117 in I6.31 and 9119 in II1.17, Caesar 6.19 and 6.23) stood on places that the quotation rows 7500 and 7501 already hold. They are removed. The check had compared the loci as written ("6.19", "6 19").

- The base is 1788 (Liberty Fund's copy text, the edition with Kames's last additions, published after his death), not 1774 as the plan's row had it. The variants layer has Harris's notes and a collation of the keyed text of 1774 (3901 items), dated by the OCR of 1778; 731 cannot be dated by the OCR and were not read. A Claude Opus sample of 50 items on the Edinburgh film of 1774 found no wrong words; at 3 the Dublin reprint differs in stops or spelling.
- The collation's text of 1774 is the Dublin reprint (ECCO-TCP). Each difference was looked up in the OCR of two copies of the Edinburgh print, and 455 readings of the reprint only are left out. Harris's items were screened against the OCR of 1774 and 1778: 242 agree. Claude Opus read the other 29 on the page images; what the pages show is in content. At 5 the pages do not bear out Harris's type, or not in full (I7~1, II1~2, II8~8; II1~17 and I6~11 in part). These rest on one reader.
- The two 1788 copies differ at two places the readers found: I5.38 "then" (John Carter Brown) and "them" (ECCO), I6.61 "on" (John Carter Brown) and "en" (ECCO). The sense reading is taken. A word-by-word screen of the two OCRs kept 46 more candidates; Claude Opus read them on the page images: the copies are the same at all 46.
- II6.2 (a note): the word "by" stands only as the catchword of the page ("taken [by] / storm"). It is taken into the text.
- A slip of the XML that both OCRs and both readers missed stays. The OCR of the John Carter Brown copy reads long s as f; 7 places where the XML confuses f and long s were found ("fit" for "sit", "fait" for "sait", "favour" for "savour"). A screen listed 269 more words where long s and f give two words; Claude Sonnet and Claude Opus read them on the page images: all 269 are as the XML.
- Kames's quotations keep the spelling of 1788, its misprints among them ("delunt", "établer", "Vaubhan").
- 9 of Harris's items (titles and order of 1774) are not placed in the text.
- The glosses were translated on the text before the last corrections and moved by script (`ksk_glossfix.py`). They are not checked by hand. French passages are found by a vocabulary screen (`ksk_gloss.py`); a French passage it missed has no gloss.
- The writers Kames draws on most (Montesquieu, Hume, Robertson, Buffon, Rousseau, Raynal, the travel writers) are not in the collection. His French quotations have no source to link.
- `tools/link_editions.py` was not run.

## Kames, *Elements of Criticism* 1785 (version 1.3, 2026-12-30)

- The base is 1785, not 1762 as the plan's row had it. 1785 is Liberty Fund's copy text, the sixth edition, "with the author's last corrections and additions". A collation of the keyed text of 1762 gives Kames's revisions as a layer (6869 items). Each change is dated by the OCR of 1765 (two copies) and 1769 (one copy). 1763 and 1774 have no scan, so a change first seen in 1765 is dated "in 1763 or 1765", and one absent from 1769 "after 1769". The 1769 dates rest on one OCR. 558 items stay "after 1762": at 515 no print decides; reading them on crops would cost more than twice the budget. A Claude Opus sample of 56 items agrees with the script at 68 of 71 crops; at 3 the print has a third wording. A Claude Opus sample of 50 items of the collation on the 1762 film found no error at the 49 seen (c62.4795 not seen). Jones's notes on readings of 1762 stay out with his other notes; each place they name has collation items.
- The 1772 items on archive.org (`elementsofcritic02inkame`, `elementscritici09kamegoog`) are Dublin 1772, a reprint of 1769. `elementsofcritic0003unse`, dated 1763 there, is the Johnson Reprint (1967) of 1762 vol. III. Neither is used for dating.
- Jones corrected "printer's errors" and gives no list. The QC found seven corrections of plain misprints of 1785 and kept them (`provenance/PLAN.md`, step 1). Any others stay as Jones made them.
- Slips of the 1785 print and Kames's misquotations stay as printed. Among them: "Centention" (C2.p1s7.14), "Shadow." for Shallow and "Slender." for Silence (C21.11), "Hubibras" (C19.26), "Henry VI." for Henry IV (C20.s6.12), "tenez-vous centre les deux" (C21.19), and much of the French of Racine, Corneille and Boileau ("plaisible", "pouissiez", "conservir", "Ses superbs coursiers"). They are listed in `provenance/PLAN.md`, step 5.
- A slip of the XML that the two 1785 OCRs, 1762 (where Kames did not revise), the screens and both readers all missed stays. The BSB OCR is weak (mean match 0.85).
- Compounds the print divides at a line end take the form 1762 prints in mid-line where it differs from the XML ("Whitsun-week", "over-rate", "fairy-land", "sign-post"). "semi-pause" stays: glosses stand on it. Where 1762 lacks the word or also divides it at a line end, the XML's form stays.
- The glosses were translated on the text before the last corrections and moved by script (`kec_gloss_shift.py`). They are not checked by hand.
  - The merge keeps 206 of the 233 sources the translator named. It looks for the first word, or any capitalized word cut to four letters, in the context ("Aeneid.", "Horat."). The 27 others are not named near the passage.
  - The Quintilian passage in C20.s6.12 is glossed only in part.
- Kames's later books repeat passages of this one. Those passages are tables of `kames-sketches-1788` and `kames-equity-1778`, not of this edition.
- `tools/link_editions.py` was not run.

## Kames, *Historical Law-Tracts* 1792 (version 1.3, 2026-12-30)

- The base is 1792 (Liberty Fund's copy text, Kames's last revision), not 1758 as the plan's row had it. A collation of the keyed text of 1758 adds the differences of 1758 to Harris's notes (2181 items), dated by the OCR of 1761; 442 cannot be dated by the OCR and were not read. 1776 is present only as Harris's notes report it. The 14 places where the OCR of 1761 read a third wording are misreadings of the OCR. A Claude Opus sample of 50 items found 2 wrong, both by the "&" of the keyed text; the script now handles it.
- No scan of 1776 was found. Harris's readings of 1776 are not checked.
- Slips of 1792 itself stay as printed, among them "Henry IV." for Henry VI (T14.17), "1759" for 1579 (T7.41, note), "revolution" for "re-valuation" (T14.14) and "writ out to issue" for "ought" (T14.2). They are listed in `provenance/PLAN.md`, step 6.
- A slip of the XML that the 1792 OCR, the screens and both readers missed stays. The OCR of the footnotes is weak (mean match 0.72).
- Compounds 1792 divides at a line end take the form 1758 and 1761 print in mid-line where it differs from the XML ("with-held", "birthright", "new-comers", "land-rent" in T14.23 and T14.24). "market-cross", "jury-trial", "paterfamilias" and "admiral-court" stay.
- The contents of 1792 (two pages without numbers) are left out: Liberty Fund prints its own contents, not those of 1792.
- Variant T3~8, a note of 1758 and 1761, has no place in 1792 and is not placed.
- The glosses were translated on the text before the last corrections and moved by script (`klt_glossfix.py`). They are not checked by hand.
- `tools/link_editions.py` was not run.

## Pufendorf, *De statu imperii Germanici* "Veronae" 1667 (version 1.3, 2026-12-30)

- The base is not the first printing. "Genevae, apud Petrum Columesium" 1667 (The Hague: Vlacq) was not reachable: archive.org has no copy, and MDZ, HathiTrust, Google Books and the Deutsche Digitale Bibliothek refuse this session. The Berlin printing ("Veronae, apud Franciscum Giulium" 1667) agrees with the first at the two places checked (III.2 "feudum", VIII.7 "sana"). Its place among the 1667 printings is not known.
- VI.6 (p. 161): the print reads "liberalitate" under a blot (read twice on the image). The 1668 reprint, the German translation of 1667 and Bohun read "libertate". Kept as printed; probably a misprint.
- I.1: the print has Germany bounded "ad Orientem Danubio, ad Meridiem Rheno". The editio posthuma has the south and the west. Bohun has "to the West by the Rhine". Kept as printed.
- The 1706 changes (`layers/changes-1706.json`) come from a word collation with spelling folded. 940 differences of spelling and 85 of word division or abbreviation are counted and not listed. The 81 one-letter items mix spellings, misprints and real changes, and they are not told apart. Tit, VIII.1 and VIII.4 are rewritten in 1706 and stand as one item each.
- Seidler's English of the 1706 changes was put on the items by machine, from the English layer's alignment and a score. 44 of his 256 changes were placed by hand; the other 212 were not all read. Two that he sets at the head of VI.9 and VII.6 stand at the end of VI.8 and VII.5, where 1706 prints them. Two of his deletions (I.13, VII.3) have no English, because Bohun does not translate those words.
- In the English view the 1706 marks sit on Bohun's words where those are found. Elsewhere they are placed by proportion inside the aligned sentences.
- The 1706 text was read in one copy (Florence). The Naples copy was used for the gutter of p. [3] and two doubts. p. 201 "Camiolæ" (both copies print m) and p. 137 "facultas" (a broken f) are kept as printed. The mark after "MONSIEUR" (p. 6) is read as a comma.
- The letter to Laelius has Seidler's English (2007), not a period translation. It is aligned by sentence length and has no page.
- `tools/check_edition.js` reports MISMATCH, because data.json was built before the 1706 layer. With the layer's marks taken out the check is OK (`work/pufendorf_statu/psi06/check_edition_without_1706.js`).
- Bohun's English is Liberty Fund's text. Seidler's brackets were decided by his notes and by EEBO-TCP A55717 (the 1690 issue), and four changes he made without a mark were set back to TCP. 133 smaller differences from TCP (single words, word divisions, Seidler's spelling corrections) stay, listed per unit in `provenance/english_bohun.json` (`tcp`). They were not read on a 1696 scan. The 1696 page breaks come from the XML and were not checked against a scan either.
- The alignment is by sentence length. Bohun renders freely and adds sentences of his own. At VI.7 the alignment is one sentence off (pairs 13–15), and a flag there marks the Latin only. IV.1: Bohun does not translate the last Latin sentence, which has no English.
- 345 translation flags, read twice (Claude Sonnet, then Claude Opus, 2026-12-24): 236 kept, 86 revised, 23 dropped. 322 remain, 3.0 a unit, many more than the prompt expected. 42 have no English words.
- No divergence screen was run.
- No reuse table. The texts Pufendorf names (Tacitus, Caesar, Conring, Hippolithus a Lapide, the Golden Bull, the Peace of Osnabrück, Leopold I's capitulation) are not in the collection. Carmichael's *Supplementa* (II.8.12) and Thomasius's *Von den Mitteldingen* (H.1.3, H.1.10) name the book without shared wording; their editions have no rows for it.

## Turnbull, *Observations upon Liberal Education* 1742 (version 1.1, 2026-12-31)

- Quotation marks (version 1.1). Each of Moore's double marks was read on the film, and the 63 that 1742 does not print are left out. One stays, not settled: P3.5.26, after "putamus?", on a stained page. The 43 marks the OCR reads itself, outside its sample of 11, were not read on the film. The 140 marks Claude Sonnet read as present were not read a second time. The single marks were read only in P1.40. The 23 other pairs were not read, and the OCR suggests that 1742 sometimes prints a double mark where Moore has a single one (P3.3.16).
- One copy of 1742 was found online, the ECCO film. Faint places were read on it alone.
- "found" (P1.98, "must not the instruments and utensils be found and in good condition") stays: 1742 prints an f with its crossbar, though the sense wants "sound".
- Quotations stay as Turnbull prints them, where they differ from their sources: Pope's "Verse and sculpture bore" has no "The" in 1742, and 1742 prints "on art" where Pope has "to art".
- The reuse screen takes four passages of the *Principles* (M1.5.4, M2.3.18) and of *Ancient Painting* (C7.36, C7.38) for Shaftesbury from their wording. Turnbull does not name him there. They are dropped as a common source. The epistle dedicatory of *Ancient Painting* (Ep.7 to Ep.17) is taken as Turnbull's own prose.
- The 15 rows of the *Ancient Painting* table point at unit ids of `turnbull-ancient-painting-1740` (Ep.7, Ep.8, Ep.9, Ep.10, Ep.11, Ep.12, Ep.15, Ep.17). The 6 rows of the *Principles* table point at C4.6.4 of `turnbull-principles-1740`. They break if those editions renumber.
- The edition keeps two spaces at 444 of its page breaks, one on each side of the marker, like the four editions in the Collection entry below.
- The glosses were not checked by hand. The Greek has no accents, as in the print and the XML.
- `tools/link_editions.py` was not run.

## Turnbull, *Education for Life* 1718–1746 (eight editions, version 1.0, 2026-12-22; the *Miracles* 1.1, 2026-12-30)

- Turnbull's graduation theses (Aberdeen 1723, 1726) are left out. Liberty Fund prints only Silverthorne's English. They wait for a scan of the Latin; Silverthorne's English would be their English layer.
- The letters and "The Religion of the State" have no witness beyond the editors' text: no scan of the manuscripts is open. A slip of the XML that both readers missed stays.
- The six prints were checked against the OCR of one or two copies and by two readings. Christianity's OCR is poor (0.635 of the words match), so a slip there that the readers missed is more likely to stay.
- The print's own misprints stay where the editors keep them ("sufficent", "forciby", "wordly", "seting"); the editors' silent corrections of misprints are kept too ("morse" for "more"). The line is a judgement.
- The *Miracles* is the third edition (1739). Since 1.1 the readings of 1731 and 1732 are a variants layer (244 items). Not compared: capitals, punctuation, italics, word division and headings. 157 places that the script set aside as OCR noise were not read; of 14 read, 2 held a change. One word under an ink blot is not read (P2.8.9).
- Only Turnbull's parts of the *Three Dissertations*, the Justin and the *Treatise on Ancient Painting* are in the collection: the translations and the rest of the *Treatise* are not.
- The *Impartial Enquiry* and the *Principles* both appeared in 1740. The row between them (E.29, C3.6.35) is filed under the *Impartial Enquiry*; which came first is not known.
- The merge's source check dropped 35 gloss sources where Turnbull abbreviates the author. The converter puts them back by its own rule.
- `tools/link_editions.py` was not run.

## Millar, *An Historical View of the English Government* 1803 (version 1.2, 2026-12-30)

- The base is 1803 (Liberty Fund's copy text), not 1787 as the plan's row had it. Books I and II stand in the form of 1803. The readings of 1787 and 1790 are a variants layer (`changes-1787-1790`, 279 items), found by a collation of the OCR and read on the page images. Not in it: places where neither print's OCR differs from the text, differences the rules set aside as OCR noise (about 6,000 places, not scanned by eye), and differences of more than twelve words. Capitals, punctuation, italics and word division are not compared. 1787 and 1790 share one layer; the card names the print. 18 items give 1787's wording for a longer 1803 passage; some of these readings cover only part of the span (II.1.66).
- The text is Phillips and Smith's (OLL XML), checked against the OCR of two copies of 1803. Only the places where both OCRs agree against the text, and the readers' proposals, were read on the images. A slip that the OCR of either copy shares stays.
- Restore or keep: wording and spellings Liberty Fund changed are restored; its corrections of plain misprints are kept; the misprints of 1803 it prints are kept ("thoses", "herished", "admited"). IV.7.32 keeps its "remains", and IV.7.21 restores the print's "have occurred ... have been". The line is a judgement.
- 1803 differs from 1787 and 1790 in places that may be misprints of 1803: "that latter district" (1787 "larger"), "public bargains" ("burdens"), "the investure", "those matters" ("latter"), "in this reign, by tending" ("which, by tending"). At Ic5.0.2 the catchword of p. 127 is "and", but p. 128 begins "a landed territory". The edition follows 1803. The layer `changes-1787-1790` gives their readings.
- The Latin misprints of Millar's notes are kept as 1803 prints them ("Mercatura antem, si tennis", "mentcantur", "cupictus", "roceribus", "constitutentis", "potuis"). The glosses translate the sense; their notes name some misprints. The glosses were not checked by hand.
- Vol. I, pp. 96 and 97 are wanting in the BSB copy; they link to the copy of the Digital Library of India.
- The 17 rows of the *Ranks* table point at unit ids of `millar-ranks-1806`. They break if that edition renumbers.
- `tools/link_editions.py` was not run.

## Millar, *The Origin of the Distinction of Ranks* 1806 (version 1.2, 2026-12-31)

- The base is 1806 (Liberty Fund's copy text), not 1771 or 1779 as the plan's row had it. The readings of 1771, 1773 and 1779 are one variants layer (`changes-1771-1779`, 1,798 items; it replaces `changes-1779`). Its 179 items of 1779 are those of 1.1. Not in them: places where neither 1779 film's OCR differs from the text, and differences of more than three words. Two places of 1779 were not read, the type being broken on the film (n015 pudicitia, n019 inter). Capitals, punctuation, italics and word division are not compared.
- Error of the 1771 and 1773 items, measured: Claude Opus checked 30 readings of round 1 (Claude Sonnet). 27 were right, 2 were corrected without a change to any word the layer uses, and 1 stayed unsure. That is 0 wrong words in 29 (the upper 95% bound is about 10%). Of 15 places the script settled, 13 were read and all 13 confirm it. 1,298 of the 1,619 items come from the OCR alone. Their cards end in "(OCR)" and may keep an OCR fault (a word division such as "Whenthey", a word cut at a line end).
- Unsure, not in the layer: q0465 (C3.1.8 n1). In 1771, "It" after "8vo." may be the note going on or the catchword of the text.
- 46 places of 1771 were not on the pages Claude Opus read in round 2. That is 63% of its 73 places; 8 of its 16 pages held none of their places. 9 of the 46 have a partial reading from round 1. No third round: the job stopped at its $7 cap. Keys and the readers' hints: q0018, q0019 (C1.1.8 n0: on p. 5); q0192-q0196 (C1.4.7: perhaps on p. 49, or absent); q0240-q0243 (C1.4.24: on p. 61, not p. 62); q0270-q0274 (C1.5.3: probably on p. 65); q0314-q0317 (C1.6.11: maybe on p. 78, or absent); q0320-q0323 (C2.1.3: not on pp. 76-77); q0521-q0523 (C3.1.27: not on p. 137); q0526, q0527 (C3.1.27: before p. 139); q0548, q0554, q0555 (C3.2.6-7: only faint show-through on p. 142); q0551 (C3.2.6: not on p. 142); q0650-q0654 (C4.2.7: the page before p. 164); q0666, q0667 (C4.2.15: on p. 169); q0674 (C4.2.25: near the top of p. 171); q0722, q0723, q0725, q0727, q0728 (C5.3.9: maybe the facing page of p. 190).
- 106 more places of round 1 are not in the layer, nor the passage q0624. Round 1 did not find 95 of them on its crops, and round 2 did not take them up (its budget): q0003, q0004, q0025, q0039, q0041, q0043, q0059, q0070, q0071, q0085, q0098, q0099, q0104, q0106, q0108, q0112, q0113, q0135, q0138, q0162, q0169, q0222, q0239, q0250, q0255, q0275, q0319, q0325, q0341, q0376, q0413-q0415, q0433, q0453-q0455, q0464, q0467, q0468, q0470, q0499, q0502, q0512, q0513, q0517-q0519, q0524, q0529, q0536, q0545, q0546, q0550, q0552, q0583, q0600, q0614, q0616-q0619, q0638, q0656, q0657, q0684, q0685, q0687-q0690, q0692-q0694, q0700, q0701, q0703, q0707-q0709, q0711, q0717, q0718, q0720, q0736, q0749, q0750, q0760, q0775, q0780, q0784, q0785, q0789-q0791. 7 were left unsure: q0029, q0058, q0184, q0391, q0424, q0515, q0576. 4 were read only in part: q0178, q0179, q0201, q0683. The list, with units and notes, is in `work/millar_ranks/r71/write.json`.
- Not read: 631 places the script set aside as OCR noise, 284 of them with real words in the Dublin OCR. In a sample of 20, at least 3 hold a real 1771 change. A Claude Sonnet round on the 284 would cost about $1.1.
- Not compared: 167 word places where the Dublin OCR has no reading and 1773 has the text. In a sample of 20, 12 were read and 11 read as 1806.
- The order of paragraphs is compared only at C4.2.13. There 1771 goes on to "The same circumstances, by which the estates of different proprietors were united in one barony", without the feudal incidents (C4.2.14-C4.2.22). A general test of order flagged 49 parts and was too noisy to use.
- The Introduction is not compared word by word with the Preface of 1771. Int.1, 2, 15 and 16 point to P71.1, P71.2, P71.5 and P71.12. Int.3-14 are items "added after 1773". The Preface of 1773 is not compared.
- The 1779 reading at a 1771 item comes from the 1779 OCR, not from a reading. "After 1773" means that the 1779 OCR does not show the 1771 reading.
- One layer holds the three prints. The viewer shows several variants layers (since 98a99f6), but `mil_collate.mark_data` writes one item id and one title per mark. Two layers would need a change to that shared tool.
- 1806's own misprints stay where Garrett keeps them ("usuage", "descripions", "irrationibus" for Tacitus's "irritationibus", "at the same it", "not convenient" for 1779's "not inconvenient", "effect" for "affect"). Garrett's silent corrections of other 1806 misprints are kept ("logded", "beween", "fatres"). The line is a judgement.
- Punctuation was checked only where both 1806 OCRs agree against the text. A comma or point that differs elsewhere stays (1806 "abhorrence, Mr Millar", Garrett a point).
- The note marks are those of 1806, which starts them again on each page. All 235 were read on the two copies of 1806: the rule gives 232, and three print † (pp. 134, 216, 266). 11 units hold two notes with the same mark, as 1806 prints them on two pages.
- Line-end hyphens at 1806 page breaks are dropped unless the text prints the word with a hyphen elsewhere. "whereever" (C2.1.16, C5.3.9) keeps Garrett's form: 1806 breaks it at a line end in both places.
- The Greek (Herodotus, Aristotle, Homer) is printed with few or faulty accents, and is kept as printed.
- `tools/link_editions.py` was not run.

## Pufendorf, *Einleitung zu der Historie der vornehmsten Reiche und Staaten* 1682 (version 1.1, 2026-12-30)

- The licence: the TEI header of the DTA text (2025-02-28) gives CC BY-SA 4.0; the DTA's OAI record for the same text gives CC BY-NC 3.0. The edition follows the TEI header and distributes the text and the page transcription under CC BY-SA 4.0. The collection is for non-commercial academic use, which the NC licence also allows. The DTA was not asked.
- The prints of 1683 (BSB Eur. 612) and 1684 are two new settings, page for page with 1682, of one revised text: words, names and facts changed, most of the Errata applied. The plan's first account of the 1684 print (provenance/PLAN.md, step 0, item 2) and Seidler's report of no difference hold for omissions and additions of passages only, not for wording. The layer "1683 and 1684 editions" has 204 items where the OCR of both prints agrees. Not read: 251 places where the two OCRs disagree or one fails, and 16 figures. Not compared: 8,020 places where one print differs, the side notes, and spelling.
- Three §§ are numbered wrong in the print: "§. 1." for II § 12 (C.2.12), "§. 12." for VIII § 17 (C.8.17), "§. 19." for XII § 16 (C.12.16). The ids follow the sequence; the text keeps the print. Six page numbers are misprinted (142 for 242, 282 for 382, 578 for 575, 566 for 596, 790 for 799, 790 for 816); the edition gives "142 [242]".
- The side notes come from the DTA. The second reading replaced the notes of 137 pages. 17 line ends without a hyphen were read on the images and joined (`tools/transcription/pei_fix.py`); two of them are not sure (scans 31, 551). The notes stand as the margin text of their §, joined with " | "; their lines are kept only in the page files.
- The English layer leaves out Crull's dedication and his chapter XIII (Sweden), which have no German counterpart. Seidler's marks were removed by script. The alignment is by machine. 1,242 translation flags: Claude Opus checked those of severity 3; the 1,149 of severity 1 and 2 have one reader. Crull may follow the revised text of 1683 and 1684; 12 flags on changed words say so, and the places not read may hide more.
- The Errata stand as the layer "Errata of 1682". At 3 (pp. 300, 317, 389) this copy prints the right reading; the BSB copy of 1682 reads "Pomingo" at p. 300, perhaps a correction made during the press run. The script's placements were not read on the images.
- The English layer follows Seidler's text, which misreads the 1695 print at least once: "of no final consequence" (C.3.9), where 1695 reads "of no ſmall conſequence" (EEBO-TCP A56253).
- Two gaps of the transcription are filled in 1683 and 1684 but not read on the 1682 images: "Tha[?]en" (Vorr, "Thaten") and "d[?]" (C.1.11, "da"). Seven suspect forms of the transcription were not read (Niederläd, bereden, we[?], Partey, Eunvohner, emblösset, weñ).
- The 172 items of "1683 and 1684 editions" taken from the OCR alone rest on both OCRs agreeing; only the sample before the rules were refined measured them (2 of 39 wrong). Items on an erratum give the 1683 words without a struck span (C.1.13 reads "Guth verbahret 1683 Gut verliehret").
- `tools/link_editions.py` was not run.

## Collection (2026-12-23)

- Four editions built from the OLL XML keep two spaces at most page breaks, one on each side of the marker, against the rule in `docs/FORMAT.md` (one space, before the offset): Hutcheson's *Inquiry* (207), *Passions* (279), Turnbull's *Principles* (868) and Fordyce (292). The viewer shows one space. A fix shifts every offset after each break, in the text, the layers and the reuse rows.
- `work/latlib/segments.json`: the Latin Library's segments of Cicero's *De legibus* give a piece counter as their locus ("§ 65"), not Cicero's section, which stands in the segment's text ("[31]"). De Lolme's and Turnbull's reuse scripts read the section from the text; any other script that cites *De legibus* from these segments gives a wrong locus.

## De Lolme, *The Constitution of England* 1784 (version 1.1, 2026-12-30)

- The base is London 1784, De Lolme's own English in its last revision (Liberty Fund's copy text), not the French of Amsterdam 1771 as the plan's row had it. The French original is a shorter and different book. It is not in the collection; one Google scan of it was found (archive.org `constitutiondel02lolmgoog`).
- The text is Lieberman's (OLL XML), checked against the OCR of three copies of 1784. Read: the places where two or three copies agree against the text (131) and the 38 proposals of two slips readings, on the images where the OCR was doubtful. A slip that the three OCRs share stays. So does one in the 10 short notes the OCR did not align with, unless a reader caught it.
- 1784's misprints that Lieberman keeps stay where the print has them ("resolulution", "beomes", "exorbibitant", "a Gentlemen", "by a act", "The principle articles"). His silent corrections of other misprints are kept ("Statutes", "Plaintiffs" and four more). The line between the two is his, and a judgement.
- "sailed" for the XML's "failed" (B2.20.19, note): Claude Opus read a long s in the three copies of 1784 and the film of 1781, and was sure on two copies of 1784. It still rests on the shape of one letter.
- Where a note mark of the print stands between two stops ("contests. (a).", "&c. (b)."), the edition drops the mark and keeps both stops ("contests..", "&c..").
- The French: 5 passages are glossed (version 1.1); the 5 that De Lolme translates himself are not. The 26 gloss sources the merge dropped are restored by `tools/transcription/dlc_glossfix.py` from De Lolme's short citation forms ("Tit. Liv.", "Cic.", "Tully", "Stat."). `sys_gloss.py merge` still drops 14 of them, so the fix must run after each merge. One label ("Livy" on "imperium in imperio") stays removed.
- Montesquieu, Blackstone, Rousseau, Hume and Livy, whom De Lolme uses most, are not in the collection.
- `work/latlib/segments.json`: the 351 De legibus segments of The Latin Library give a piece counter as their locus ("§ 65"), not Cicero's section, which stands in the segment's text ("[31]"). `dlc_reuse.py` reads the section from the text (2.31). Any other reuse script that cites De legibus from these segments gives a wrong locus. The shared file was not edited.
- `tools/link_editions.py` was not run.
- (version 1.1) The 1775 layer (`changes-1775.json`) dates each item by the OCR of 1777 (two copies) and 1781 alone; no page of 1777 or 1781 was read. 131 items of words and 15 parts not in 1775 are not dated to one edition ("after 1775", "after 1777", "by 1781").
- (version 1.1) The 1775 layer holds only places where an OCR of 1775 differs from this text. A change that both OCRs miss, or that the OCR rules take for noise, is not in it. Capitals, punctuation, italics, figures and word division were not compared. A Claude Opus blind sample of 36 items found 2 wrong (p0138, p0246).
- (version 1.1) The two copies of 1775 differ in the dedication, a press variant: the film reads "BY HIS MOST OBEDIENT HUMBLE SERVANT", the Google copy "BY HIS LORDSHIP'S MOST OBEDIENT HUMBLE SERVANT". They also differ in the note to I.2 ¶ 6: the film reads "Publico", as 1784; the Google copy reads "Publica". The layer follows the film. No other copy of 1775 was seen.
- (version 1.1) The note to II.17 ¶ 46 is not on p. 403 of 1775, so the layer takes it as not in 1775. P. 402, where the paragraph begins, was not seen.

## Marcus Aurelius, *The Meditations*, tr. Hutcheson and Moor 1742 (version 1.1, 2026-12-30)

- The text is Moore and Silverthorne's (OLL XML), checked against the OCR of the films of 1742, 1749 and 1752. Of the 447 places where the 1742 film alone differs, 292 are settled by script and 154 were read on the film by Claude Sonnet (146 as the text; the other 8 are figures or the crop, erratum 2, and three misprints of 1742 the editors correct); 1 was not found on the film. A slip that the 1742 OCR shares stays.
- Errata 1 and 2 are taken in, as the editors take them in. What 1742 prints there is given in the description of the layer changes-1749. The editors' note on IX.37, made from erratum 3, is left out.
- Restore or keep: 20 spellings the editors modernized are restored; their emendations of 1742's misprints are kept ("their masters", VIII.37, 1742 "there"; "of usurpation", Life.39, 1742 "of | of"; "your mother", IX.21, 1742 "you mother"); 1742's misprints that the editors keep stay ("possesss", "apointed", "see the Lord" for "seek"). IX.15 keeps "with out-doors" (1742, 1749; 1752 "without-doors"). The line is a judgement.
- P. 249 has no OCR on the film: Tesseract read its leaf, and its page breaks stand. The film's catalogue says p. 297 is misnumbered 296 and the pages after it follow; the edition gives the printed numbers, as Liberty Fund does.
- The printer's advertisement (last leaf) is not in Liberty Fund's edition: it is transcribed from the film and read a second time by Claude Opus.
- Layer changes-1749: 23 places the readers marked unsure (most where the crop ends at the foot of a page), 4 parts not aligned (XI.30–32, XII.25), the parts under six words and 23 contractions are not compared. Of the 504 settled places of the kinds not read in full, a sample of 52 was read. Glasgow 1764 is not compared. 8 changes rest on Claude Sonnet alone, among them the X.8 note "such" and V.31 note "we" (1752 may restore it). The 6 "don't" that 1749 keeps rest on the OCR.
- Four gloss source labels were dropped by the merge, where the note names the author in short ("Virg.", "HOR.") or not at all.
- `tools/link_editions.py` was not run.

## Kames, *Essays on the Principles of Morality and Natural Religion* 1779 (version 1.3, 2026-12-30)

- The base is 1779 (Liberty Fund's copy text), not 1751 as the plan's row had it. A collation of the keyed text of 1751 adds the differences of 1751 to Moran's appendix (2242 items), dated by the OCR of 1758; 359 cannot be dated by the OCR and were not read. A Claude Opus sample of 50 items on the 1751 film found no error.
- No copy of 1779 was found (archive.org has 1751 and 1758 only; HathiTrust and Google Books refuse this session). The XML could be checked only where Kames did not revise. A slip in a revised passage that the two readers missed stays.
- No 1779 page breaks: the XML has none.
- 90 slips of the XML corrected on the evidence of 1751 and 1758 and of the sense. Word divisions that give real words and stand in both earlier editions are kept ("where ever", "other ways", "over balance").
- Changes of 1758 that 1779 undid are found only where the OCR of 1758 reads words that differ from both 1751 and 1779 (38 places). Claude Sonnet and Claude Opus read them on the page images: at 18, 1758 has its own words (in the content of 10 items, and 4 new items "1758 only"). A change of 1758 that the OCR read as 1751 or 1779 is not found.
- 1758 and 1779 were not compared in the 135 units that 1751 lacks (28798 words). Each such unit is one item, dated by whether 1758 has it; a change of 1758 or 1779 inside it is not recorded.
- Kames argues with Hume, Clarke, Wollaston, Butler, Locke and Shaftesbury; none of the works he uses is in the collection.
- `tools/link_editions.py` was not run (see the entry below).

## Fordyce, *Elements of Moral Philosophy* 1754 (version 1.1, 2026-12-30)

- The text is Kennedy's (OLL XML), checked against the OCR of two copies. Only places where an OCR reads a real word against the text were read on the images; a slip that both OCRs miss stays.
- B1.4.3: Kennedy prints "repelled by such as are salutary"; 1754 has "repel such are salutary". The print is restored, defective as it stands. The line between a printer's error corrected and a rewording restored is a judgement.
- The page breaks are placed by OCR alignment, not read from the XML. A break can stand a word or two from the true place where the OCR is poor (leaves 7 and 100 matched weakly).
- The *Account* and the *Advices* rest on Kennedy's transcription of Aberdeen MS M 184 alone. His supplies 〈he refused〉 and 〈ideas〉 are kept; his other angle brackets are dropped.
- The Greek of B1.4.8 ("Κ ιν νοημο κυνη") is garbled in 1754 and kept as printed; the gloss reads it as κοινονοημοσύνη.
- No reuse table: the writers Fordyce names (Butler, Clarke, Wollaston) are not in the collection.
- `tools/link_editions.py` was not run (see the entry below).

## Turnbull, *Principles of Moral and Christian Philosophy* 1740 (version 1.2, 2026-12-31)

- The text is Broadie's (OLL XML), not a new transcription. It was checked against the OCR of two copies of each volume; only places where both OCRs agree against it were read on the images. A slip that the OCR of either copy shares stays.
- Restore or keep: a change of wording or spelling with no erratum behind it is restored from the print (37); a manifest misprint Broadie corrects is kept. The line between the two is a judgement ("does it follows", "an infinity wise", "carry one" kept).
- No errata leaf of vol. 2 was found in either film.
- Long paragraphs are not split: C4.6.3 has 26,689 characters.
- Divergences from Hutcheson (version 1.2): 5 places, all "partly". Two have a confidence of 0.45 (M1.1.23, M1.5.22). Only the 44 paragraphs with candidates were screened. Only the 32 pairs the screen found to treat the same question were verified; the other 39 were not read again. The Hutcheson texts were read as they stood on 2026-12-31.
- The heads of the contents were read by one reader. Only the head of Part II was read a second time.
- The 12 rows towards Turnbull's *Miracles* (8) and *Ancient Painting* (4) (version 1.1) are all the candidates Claude Opus kept. No error rate was measured.
- `tools/link_editions.py` was not run (see the entry below).

## Bayle, *Commentaire philosophique* 1686–1688 (version 1.1, 2026-12-30)

- The Toronto tome I repeats pp. 26–27 and lacks pp. 28–29. Those two pages come from the EEBO copy (microfilm, stained).
- Letters lost in the gutter (Suplément pp. 74 and 366) and under a stain (tome II p. 255) come from the edition of Rotterdam 1713. It is posthumous; the supplied letters rest on its agreement with the visible ones.
- The second reader's accent changes were put to a vote against archive.org's OCR: 85 were turned down. Where the OCR is wrong in the same way as the first reader, a wrong accent stays.
- The reading text makes the print's spacing before punctuation regular. The transcription keeps it.
- Part III's extract XXIV is printed XXVI (scan 172); the units keep the sequence. A note on BAY87 scan 144 has no call; it stands with III.20.1.
- The errata of the Suplément read "alice" for one word of p. 157; it was taken as "allée", which the text already prints. The correction adds the words the errata give.
- The Greek of BAY86A scan 50 and BAY86B scan 379 is read from worn type.
- The English layer leaves out the notes of the translation of 1708 (marked * in the OLL text) with the editors' notes. Le Libraire au lecteur, the letter and preface of Part III, the title pages and the tables have no English.
- Bayle's sources (Augustine's letters, the Fathers, Maimbourg, the controversy of the 1680s) are not in the collection. Locke's *Epistola de tolerantia* (1689) is not in the collection either.
- `tools/link_editions.py` was not run (see the entry below). The `dating` headers of the two Barbeyrac tables were set by `tools/source_dating.py` alone.

## Bellarmine, *De laicis* 1620 and *Tractatus de potestate summi pontificis* 1610 (versions 1.2 and 1.1, 2026-12-31)

- *De officio primario summi pontificis* (the memorandum to Clement VIII) is not done. Liberty Fund prints it from Le Bachelet's *Auctarium Bellarminianum* (Paris 1913). No scan is on archive.org; Gallica and HathiTrust refuse this session.
- *De laicis* rests on Paris 1620. It lacks the passages Bellarmine added by hand in 1608 to his copy of Venice 1599 (APUG 1363–1366). Tutino's English carries them. Four are flagged as additions (III.8, XI.11, XX.18, XXII.19); `changes-1870` gives them as added by Bellarmine in 1608. Shorter handwritten changes are not marked as such: where Vivès differs, `changes-1870` gives the item as changed, added or dropped in Vivès.
- Letters lost at the cut edge of the Paris scan were supplied from Ingolstadt 1588 (87 corrections). No other copy of Paris 1620 tom. II is on archive.org. Checked against Venice 1599 (`bub_gb_qJrRFGGyVPcC`): 37 confirmed by both OCRs, 38 by Claude Opus's reading, 5 differ in spelling, 6 not matched, 1 not found. They stay as supplied. The 34 marks of doubt are supplied as Venice 1599 prints the place (1.2).
- The archive.org OCR of the Paris copy is very poor (shingle median 0.19). The *De laicis* pages rest on the two readings.
- The Hebrew of coll. 507–508 is set left to right in the print. The transcription reverses it. The print's order is not kept.
- English alignment: the unit boundaries were moved by machine to the English paragraph starts. The four known misalignments (*Tractatus* III.13; *De laicis* XIX.3, XXII.14, XXII.21) are set by hand (1.2, 1.1); others may remain. Tutino translates the Vivès text; where Vivès differs from 1610 and 1620, the `changes-1870` layers give its reading.
- Reuse: 11 rows of the *Tractatus* against *De laicis* are verses of Scripture both works quote, set to possible by hand. Claude Sonnet read the 18 match rows of the incoming tables (`tools/transcription/bel_j25.py rows`): Suárez *De triplici virtute* rows 9001 and 9004 share only a verse and are set to possible (Suárez 1.5); the other 16 share a Father, a pope or a council. The 7 Grotius 1646 match rows (against *De laicis* and the *Tractatus*) rest on no verse alone and are not edited. The *De triplici virtute* table against the *Tractatus* (4 rows, all possible) was not read.
- Scripture, the Fathers, the councils, canon law and the scholastics Bellarmine cites are not in the collection. Barclay's *De potestate papae* (1609), which the *Tractatus* quotes paragraph by paragraph, is not in the collection either.
- `tools/link_editions.py` was not run (see the entry below). The `dating` headers of the two tables against *De laicis* were set by `tools/source_dating.py` alone.
- Changes layers (2026-12-31): *De laicis* `changes-1588` (67 items) and `changes-1870` (86), the *Tractatus* `changes-1870` (142). 782 places of 1588 that the collation took for OCR errors are not read. A sample of 24 held 2 differences: about 65 differences of 1588 are not in the layer. Not compared: spelling, abbreviations, the form of numbers and references, misprints that make no Latin word, Greek and Hebrew, the chapter titles, the 1588 gutter notes and Vivès's footnotes.
- `ARes14206`, the 1588 print of `changes-1588`, reads "Editio secunda. Primi Tomi pars altera" on its title page. Version 1.0 and the PLAN called it the first print; corrected in 1.2. The first edition of the tome was not looked for.
- The paragraphs restored in 1.2 and 1.1 (*De laicis* II.6, XXI.17; *Tractatus* XLI.3) were not searched for reuse. No table has rows on them.
- One mark of doubt remains in the *Tractatus*: XXI.1 "prop[?]er".

## Grotius, *De veritate religionis christianae*, ed. Le Clerc 1724 (version 1.2, 2026-12-30)

- The Naples copy lacks pp. 242 and 260. Their text comes from the London reprint of 1755, which prints Le Clerc's preface of 1724; its notes carry the numbers the 1724 opening would give them, inferred. Two blotted words of the 1755 copy are read from the Leipzig edition of 1726 and marked "[?]". A second copy of 1724 would settle both pages.
- The English layer is the London printing of 1829 from the Christian Classics Ethereal Library. Liberty Fund prints Clarke's text of 1743. The two were compared only in sample passages.
- The dedication "Veritatis et virtutis amantibus", the Analysis, the addenda to the notes, the printer's address and the Loca praetermissa have no English. Clarke's dedication to Tenison and his preface have no Latin.
- 16 marks of doubt remain in 16 places (scans 23, 24, 25, 31, 81, 86, 124, 159, 160, 167, 189, 209, 234, 244, 274, 407): words read from the sense under a blot or worn type, letters not read, a numeral, and two letters that did not print. "præcipuæ" (scan 16) may be "præcipua". They are blots and faint or broken sorts of the Naples copy; a second copy of 1724 could settle them. What 1640 reads at the 14 marks in Grotius's parts and at "præcipuæ" stands in the changes layer, as evidence only. The Latin ones rest on Claude Sonnet's readings and were not checked; "[DCXIII?]" reads "IƆCII." (DCII) in 1640.
- The 23 Greek runs cut at the old marks of doubt or at line ends were joined in 1.2 and translated again by Claude Sonnet (58 glosses replaced). These 23 translations, and the six translations and 47 notes revised in 1.1 by Claude Opus, have no second reading.
- The changes layer against Paris 1640 compares words only. Claude Opus checked 40 of Claude Sonnet's readings, all in the text: no word wrong. The readings in the annotations were not checked (the check batches c02–c07 were not run). The 30 items taken from both OCRs were not read on the page.
- Greek of the annotations against 1640: 476 of the 529 places outside the pilot are not compared. In a random sample of 53, 22 places had a word-level difference (39 of 1,055 words, 3.7%). Accents and breathings were not compared. Reading the rest with Claude Opus would cost about $22.
- The Addenda of 1640 (leaves 614–616) stand in the changes layer as 7 moved passages. Their wording is not compared word for word with the 1724 notes.
- 2,024 places that the 1640 collation set aside as OCR noise were not read; a control of 40 found 2 word differences, so about 100 may be missing. 1,208 places that neither OCR reads were not compared.
- The changes layer shows readings of 1724 that may be transcription errors, not checked on the 1724 images: "hominibu" (IV.4), "discipliua" (I.16 n12), "iu ea" (I.16 n50), "vbscuro" (I.16 n4), "everiére" (I.16 n63), "aprasset" (I.16 n113), "scribitut" (II.2 n0), "Saerdos" (III.16 n0), "prenum" (V.8 n1), "debinc" (I.7 n8), "tandemque" (I.16 n7). "mu- tare" (III.16 n24) is a line-end hyphen the transcription left unjoined.
- 1640 misnumbers pp. 421–429 as 411–419 and pp. 520–529 as 510–519. The layer gives the printed number where the running heads show it; a few numbers next to these runs may be off by up to ten pages (leaf 453 is given p. 408, the print likely 418). The page links go to the right leaf.
- `tools/link_editions.py` was not run (see the entry below). The `dating` header of the table against *De iure belli ac pacis* was set by `tools/source_dating.py` alone.

## Thomasius, six essays on church and state, 1697–1725 (version 1.0, 2026-12-22; *An haeresis* 1.2, 2026-12-30; *De crimine magiae* 1.1, the 1707 preface 1.1, the III. Handel 1.1, *Mitteldingen* 1.2, 2026-12-31)

- The *Mittel-Dingen* rests on the German of 1705. Liberty Fund's Essay 2 translates the Latin disputation *De jure principis circa adiaphora* (Halle 1695) with the German. No copy of the Latin is on archive.org; HathiTrust, Google Books and MDZ are closed to this session.
- The German of *De crimine magiae* (1704) is not transcribed. The translators drew on it; their notes on the differences are left out with the other editors' notes. The German of *An haeresis* (no. III of the *Auserlesene und in Deutsch noch nie gedruckte Schriften*, Halle 1705, pp. 211–307) is a translation layer from version 1.1.
- *An haeresis* keeps the praeses's letter (4 pages). Liberty Fund does not print it. The German of 1705 prints it ("Erinnerung des Herrn PRÆSIDIS", pp. 301–307); the German layer gives it beside the Latin.
- The copy of the 1707 preface has a reader's underlining and marginalia. The transcription leaves them out.
- The *Mittel-Dingen* section title has no imprint. "Halle, 1705" is the volume's; the publisher is not checked.
- In the Fraktur volumes the transcribers write "J" for the I/J capital. Claude Opus read every word in "I" (70) on crops of the page images; 11 were the Fraktur capital and now take "J" (KIR25 8, HNR07 2, MIT05 1), and the rest are roman or italic and stay. Two places were read on crops cut again, not by Claude Opus (HNR07 scan 37, MIT05 scan 211). REL24's decorated initial stays "ICh". MIT05 scan 116 "Item" prints like "Irem" (a broken t?) and stays "Item". Words in "J" were not read.
- Print errors followed by sequence: *Mittel-Dingen* Zugabe "9." for 6 (scan 209); *An haeresis* section "IV." for VI (scan 19), where the German of 1705 prints "VI." (p. 245); *De crimine magiae* Summaria "§. IV." for LIV. *An haeresis* note (a) of S.12 has its call on p. 38 ("quà blasphemos & seditiosos, (a)") and the note on p. 39. The build looked for the call only on the note's page.
- *An haeresis*, letter: two gaps on scan 47 ("mit Ge[...] zwingen"; "Christlichen [...] be und das Christliche Wesen unter ꝛc."). The German of 1705 has the passage whole (p. 306, scan 310): "mit Geſetz zwingen und dringen will denn in einem Chriſtlichen Volck ſoll und kan kein Zwang ſeyn / … ſo gehet bald der Glaube und das Chriſtliche Weſen unter ꝛc." The German layer shows it; text.json keeps the gaps.
- *An haeresis*, S.12: the foot of p. 39 (scan 41) is cut off in the copy, and the end of note (a) and notes (b) to (d) are lost. The German of 1705 gives them in German (pp. 291–293), in the layer.
- *An haeresis*, German layer: the alignment is by machine. 575 of 735 groups are one to one and 146 merged. The title page is one group of 20 Latin to 1 German. Weakest: Latin with no German in S.1 ("Sed Tu fortè, Orthodoxe …"), S.10 ("An eo tempore …"), S.12 ("Quis numerare posset …") and Ep (the German quotation "Welches denn einem jeglichen …" and "Ille vero locus …"); German with no Latin in S.5, S.7, S.11, Sum (3) and Ep (1). Most come from length. One omission is real: S.12 "Equidem Pontificiorum minûs astuti …", absent from the German (p. 292), as Liberty Fund notes. It shifts the groups after it by one sentence.
- *An haeresis*, German text: 32 of 98 pages were read twice. The error measured on 10 pages drawn at random is 0 in 2,215 words of text. The other 66 pages rest on one reading and the item's OCR (76% of words agree). The German was not collated word by word with the Latin (for example, its note (f) of S.3 adds three references). The second scan of the volume (the Fraktur copy behind MIT05) was not read for no. III.
- *An haeresis*, German text: the long s was restored by rule on scans 234–253 (860 letters); the rule may err on compounds not checked ("halſſtarrig", "Handwerckſman", scans 250 and 236). Scan 229 prints signature "R" where the gatherings want P 1.
- The OCR check is weak for the Fraktur copies of 1705 and 1707 (median shares 0.17 and 0.31). Those pages rest on the two readings.
- Incoming links: 50 later texts of the collection, and the six essays among themselves for citations, were screened for the six essays by name, title and shared wording (`tools/transcription/thoess_links.py`). No shared wording beyond stock phrases. 3 candidates; Claude Sonnet kept 1: the III. Handel S.2 cites the *Mittel-Dingen* § 1 (H.1.1), now a row of the III. Handel's table against the *Mittel-Dingen* (step IL, 1.1). The row was not read again by Claude Opus.
- `tools/link_editions.py` was not run (see the entry below).

## Hutcheson, *Essay on the Passions* 1728 (rank 19, version 1.2, 2026-12-29)

- The variants layer gives the readings of London 1742. Garrett's 437 notes are checked against two copies of 1742 on archive.org, and 15 changes he does not record are added (453 items). 276 notes rest on the OCR of both copies; a sample of 25 read on the page had no error.
- 99 items rest on Claude Sonnet's reading alone. In a sample of 23 of his agreements Claude Opus found no word error and 2 wrong stops. About 9 wrong stops may remain among the 99.
- Three marginal titles of 1742 are unread: III.5.2, p. 129 (the letters after "supe" and the stop before "by"); III.6.6, the second "Support against Death." (not found beside the paragraph on pp. 198–199; p. 197 not seen); III.3.3, p. 70 ("Castle-building" and the stop after "Reluctance").
- The Greek of the paragraph 1742 adds after IV.1.9 (tn281) is not checked. The rest of the three long added passages (tn281, tn303, tn367) is checked by the two OCRs only.
- tn329: the print has "Signification" without Garrett's comma at the place found. His note may mean another "Signification" near it. Not settled.
- In tn036 and tn354 Garrett's reading of 1742 repeats his 1728 text. The print differs ("Heats", tn036; "Observer." without the following words, tn354). The items say so.
- Copy B (the facsimile) has pen commas and worn type. Copy A is followed where the copies differ.
- pas_data.py drops Hutcheson's bracketed words in Garrett's note 303 as if they were Garrett's. The layer restores them in tn303. pas_data.py is unchanged.
- The System's rows on the Essay that change in 1742 are not marked (J14). A script can mark them with no readers: a first count finds 3 rows (11000, Pref.16, tn024; 11008, III.1.3, tn079; 11011, IV.6.5, tn405).
- London 1730 (the 1728 sheets with a new title page) is not compared. Burlamaqui 1747's rows still cite the archive.org text of 1730.

## Hutcheson, *Logicae compendium* 1778, *Synopsis metaphysicae* 1744, *De naturali hominum socialitate* 1756 (version 1.0, 2026-12-20; the *Synopsis* 1.1, 2026-12-29)

- The *Logic* rests on the reprint of 1778 and the oration on the reprint of 1756. Liberty Fund translates the first editions (1756; 1730). No copy of either is open to this session on archive.org; HathiTrust and Google Books are closed. A collation with a first edition would show whether the reprints change the text.
- The oration's title page is wanting in the copy. The imprint "[Glasguae (Glasgow): R. and A. Foulis], 1756" is supplied.
- The *Logic*'s Part I has no chapter IV in the print of 1778. Liberty Fund's chapter 4 stands inside unit I.3. Whether the edition of 1756 has a chapter IV is not checked.
- The *Synopsis* units are cut at the side notes by script (`tools/transcription/hutlat_data.py`). Five cuts stand more than 80 characters from the side note's line (scans 60, 95, 101, 106, 115). Three units start after a colon or semicolon (II.2.3, II.4.4, III.5.10).
- The errata of the *Synopsis* (scan 8) are not applied to the text.
- 15 marks of doubt remain in the *Synopsis*, where the film's strip of the facing page hides the edge; 3 in the *Logic*, under dark patches. A second copy (the *Synopsis* of 1749, archive.org `synopsismetaphys00hutc_0`) would settle the *Synopsis* places.
- (2026-12-29, the *Synopsis* 1.1) The changes of 1744 against the first edition (Glasgow 1742) are a variants layer (`layers/changes-1742.json`, 728 items). It was found by a collation of two OCRs of the 1742 film (`tools/transcription/met_1742.py`). Claude Sonnet read 281 places on the images and Claude Opus checked 135 of them. Measured on a Claude Opus sample: the words both OCRs agree on, 20 of 20 right; the additions the collation found, 9 of 20 right as found (in 9, 1742 has 1 to 6 of the words, 32 of 944; in 2, other words in place of a part); places taken as unchanged, 20 of 23 right. 67 additions were not read on the page. Where no reader saw a place, a recast sentence shows as an addition. Not compared: capitals, accents, punctuation, word division, spelling, Greek, the side notes of 1742, headings, the errata.
- (the *Synopsis* 1.1) Known error: the end of I.4.5, "IV. ALIA est ENTIS Divisio; in FINITUM, et INFINITUM", is marked as added. The OCR of 1742 suggests 1742 has the sentence with FINITUM and INFINITUM the other way round. Six additions carry a card that the OCR of 1742 has other words beside them (I.3.0, I.4.6, I.4.18, II.2.10, III.3.3, III.3.7). A reading round on the 67 unread additions would settle these.
- (the *Synopsis* 1.1) Where 1742 has a word more than 8 words away, the layer shows a dropped item and an added item, not one change ("haud certam", II.1.1; "Rebusque ipsis temere", I.1.4).
- (the *Synopsis* 1.1) 1742 p. 38 (II.1.16) may print "diccbantur" for "dicebantur" (a faint letter). The layer gives no change there.
- On ten dark pages of the *Logic* film archive.org's OCR holds no words, so the shingle check says nothing there. Those pages rest on the two readings alone.
- `tools/link_editions.py` was not run. Run now, it would also rewrite 26 older tables: it adds `toScore`; it drops 27 `toUnit` links that the passes set, all in the *System*'s tables against the *Inquiry* and the *Essay*; it changes 19 more in five tables (those two, Culverwell against Suárez, DIBP against *De jure praedae*, Thomasius against the *Elementorum*). The dating headers of the two new tables against the *Institutio* are set by the converter.

## Hutcheson, *A System of Moral Philosophy* 1755 (version 1.2, 2026-12-30)

- The base is the Liberty Fund text from its PDF, not a print. It was checked against the 1755 OCR (93.2% of the words match), not read word by word. The PDF text has no italics.
- The manuscript readings are the editors'. They were not checked against Glasgow University Library MS Gen. 110.
- The dedication stands on unnumbered pages. The viewer labels them by its fallback ("I p. s9").
- The *Inquiry* and the *Essay* are read from archive.org OCR of their second editions (1726, 1730). The source passages are OCR text. The later editions (*Inquiry* 1729, 1738; *Essay* 1742) were not compared.
- The parallels with the *Institutio* rest on one reading by Claude Sonnet. 40 of the 147 pairs the editors name have no row. The viewer lists the rows under the Institutio units as "reused in"; for this table they are parallels.
- English against Latin was not run for Grotius, Pufendorf and Cumberland. The reuse rows cover 5 of Hutcheson's 42 mentions of the sources the collection holds.
- The glosses were not checked by hand.

## Thomasius, *Institutiones jurisprudentiae divinae* 1688 (version 1.4, 2026-12-30)

- "Deus" set in small capitals inside italic passages (scan 852 "DEUM") is transcribed both as "DEUM" and as "Deum", in or out of the italics. Not made uniform.
- Four marks of doubt are left in the transcription, on scans 49, 348, 542 and 789. Both 1688 copies show the same broken or faint sort at each place. The Halle printing of 1702 reads "adduceret", "declarandi", "Heres" and "privigni".
- The German pages of the Dissertatio (scans 77–94) are in Fraktur. The MDZ OCR fails there, so the QC against the OCR does not check them; the second reading is their only check.
- Two § numbers are misprinted and kept as printed: II.1.151 ("§. 51."), III.2.230 ("§. 203."). The unit ids follow the sequence.
- The 1730 layer (729 items) reads only the places the OCR collation could not settle. The script judged 9,405 places OCR errors; round 2 read the 137 where both copies agree on other words. Of 40 such places read as controls, 3 were changes, and 2 of the 3 are not of that kind: some 5% of the places not read may hide a change, mostly of one word (range about 1% to 17%). Reading them all would take about 370 batches of 25 for Claude Sonnet, eleven times round 1. A tighter filter was not tried.
- The 1730 layer does not compare Greek (60 places), 26 places among German or French words, or the headings. 1702 was not used: an item dated "after 1694" may be of 1702 or later. 51 items are not dated: 23 changes Claude Opus saw beside a checked place (not checked a second time), 14 places the first reader called "same", 8 not found in the 1694 OCR, 6 on the title page. Where Claude Opus changed a reading, the 1694 reader had compared the page with the first reading.
- The types "1688 misprint corrected" and "misprint in 1730" rest on the word being found nowhere else in the collection's Latin. A rare real form can pass for a misprint: II.6.35 "strinxit" for "stringit" is typed a misprint of 1730.
- 1730 is posthumous: Thomasius died in 1728 (own knowledge).
- From 1694 the later editions add Thomasius's notes (about 6,100 lines on 525 pages of 1730), chapter summaries and a Quaestio de definitione favorabilium et odiosorum. Their OCR is not usable as text. A transcription would cost about $6-8. Deferred.
- Ahnert follows 1730 at I.1.75 (his note 10) and at 5 flags (Diss.37, I.1.29, I.1.120, I.1.144, II.1.148); each flag's note gives the 1730 reading. At I.1.16 the English renders 1688. At 224 flags both 1730 copies read the 1688 words by script; in 40 controls the script missed 3 changes.
- The reuse tables cover 34 of Thomasius's 59 mentions of Grotius by name and 5 of his 28 of Pufendorf; 36 rows of step M were added in 1.4 after a Claude Opus check. 48 of the 79 mentions read have no row. Most of the Pufendorf mentions without a row are in the Dissertatio and name him without a passage.
- (version 1.4) Divergences against *De jure naturae*: 51 written. The screen read 395 sections, those with a row of the DJN table and the 120 nearest by vocabulary; the other sections were not screened against DJN.
- (version 1.3) The converter writes the table to *De jure naturae* from the pass. 4 short rows take the pass's unit again: 9171 IV.12.9, 9226 I.3.8, 9353 VI.2.4, 9374 I.1.13. Version 1.2 had other units there from a `tools/link_editions.py` run (J01).
- Diss. § 41 says the canons of I.1 §§ 66-77 come from DJN I.5, but two have no counterpart in that chapter: § 72 (the error of a third) and § 75 (just and unjust fear). They may come from another chapter (fear in pacts is III.6); not searched.
- The Digest, which Thomasius cites, was not compared. The collection holds Book I only.

## Hutcheson, *Philosophiae moralis institutio compendiaria* 1745 (version 1.2, 2026-12-30)

- The base is Turco's text from the OLL PDF, not a print. No scan of 1745 was found. The text was checked against the Dublin reprint of 1787 by OCR collation, not read word by word.
- The 1742 readings are Turco's. They were not checked against a 1742 copy (Boston copy, archive.org philosophiaemora00hutc). Turco leaves most changes of style unmarked.
- Six readings inside Turco's 1742 text look like misprints and were corrected without a scan (sempre, servavetur, praeferibere, debunt, defunti, numera). Others were left: craebriora, ereditate, corpisve, provisiores.
- Greek: g31 "ὑψικάρδιον" has an uncertain first letter. Four strings were restored without a scan (g47 on 1787 scan 244 not read; g50, g52, g54 in the English notes).
- The English notes may keep short comments of Turco's in brackets under 60 characters; the longer ones (52) were removed.
- Hutcheson's English works in the collection (*Inquiry* 1726, *Passions* 1730) were not compared: English against Latin.
- Reuse finds shared wording only. Hutcheson paraphrases Carmichael and Pufendorf more than he copies them; most of that debt is not in the tables.
- Translation flags may mark places where the 1747 translator follows the 1742 Latin.

## Carmichael, *Supplementa et observationes* 1724 (version 1.7, 2026-12-30)

- The 1724 print heads the observation on I.7 § 3 (the golden rule) "§ II.", so the edition keeps it under § 2 as its second observation. Silverthorne numbers it I.7.3.i. Moving it would change a note index that other layers may cite.
- Silverthorne's numbers that do not match the Latin, read as: "[I.3.5.i]" in the chapter on parents and children = II.3.5 (1); the second "[II.2.4.i]" = II.2.4 (2); "[I.9.6.i and ii]" = one English text for I.9.6 (1) and (2). Thesis "XXXXVIII." of the OLL text is corrected to XXXVIII.
- The observation on advocates and physicians (II.18.10, mark *) has no number in the 2002 edition; it ends the editors' chapter 21.
- The editors give Carmichael's cross-references as their own pages and chapters ("chapter 18" for "Cap. XI."). The layer keeps them as printed.
- 317 of the 517 observations have no English: the 2002 edition leaves them out.
- Seven citations of *De jure naturae* read "b. t." where Carmichael means "h. t." (hoc titulo). The film shows "b. t." at scan 353; the other places were not looked at. The text stays as transcribed; `car_cite.py` reads both as "h. t.".
- Citations by "h. t." rest on a map of *De officio* chapters to the *De jure naturae* chapters they abridge (`car_cite.py`, HT). *De officio* I.1, I.4, I.9, I.12, I.15, II.1 and II.18 draw on several chapters and have no entry; no "h. t." citation falls in them.
- II.6.9 cites "J. N. & G. b. t. § 3." (VII.2.3), which does not hold the point; the shared wording stands in VII.2.7–8. No citation row.
- Barbeyrac's French (PUF34, DEV56) and his notes are not compared. Carmichael names Barbeyrac's notes on *De jure naturae* (II.11.2, II.17.8); no row points to them.

## Pufendorf, *Elementorum jurisprudentiae universalis* 1672 (version 1.4, 2026-12-31)

- Who wrote the appendix on the moral sphere (App.0) is not settled. The appendix cites "Erhardi Weigelii disput. de Duratione" (Leipzig 1652) by name.
- The print sets the preface as one paragraph: Claude Opus read the six page images (2026-12-30) and found no paragraph start after the first line. The units Praef.1–6 divide it at its page breaks, the only division the print gives; a word cut at a page end stands in two units. Behme's three paragraph breaks in the English are his own.
- The English layer is Behme's revision of Oldfather (2009), not Oldfather's text of 1931. The Carnegie volume of 1931 is not in the collection.
- *De cive* is not in the collection; *Leviathan* is (`hobbes-leviathan-1651`, since 2026-12-30). Pufendorf names *De cive* in the preface (Praef.5) as a debt; no row can point to it.
- The first edition (The Hague 1660, MDZ bsb10565726) is not collated.
- Divergences (1.4): every unit was screened against the section of Grotius closest to it by vocabulary (299 pairs, Claude Sonnet); Claude Opus verified 34 and kept 19; 34 items in all. A difference from a Grotius section other than the closest may be missing. Four items stand at confidence 0.5 (Def.5.0, Def.12.34, Def.13.23, Obs.5.16); in Obs.5.16 the two differ in method only.

## Cumberland, *De legibus naturae* 1672 (version 1.4, 2026-12-28)

- *De cive* is not in the collection. *Leviathan* is (`hobbes-leviathan-1651`, since 2026-12-30), but no pass has run from Cumberland to it: Cumberland argues against Hobbes in nearly every chapter, and no reuse row or divergence points to *Leviathan* yet.
- The Berkeley copy lacks the Prolegomena; they come from the Michigan copy, a dark Google scan. The two copies are not collated elsewhere. The Dublin 1720 and Lübeck 1683 editions are not collated.
- 7 marks of doubt are left on 3 pages. In the Latin errata (scan 458), "dele a[?].": the letter after "a" did not print in either copy ("ad"?). 6 in Maxwell's English on pp. 155–156 (scans 363–364), where a tear across the leaf took the words; no other copy of Maxwell is open on archive.org. The other 34 were read on full-resolution crops by Claude Opus (version 1.4). List: `editions/cumberland-de-legibus-1672/provenance/open.json`, `doubt`.
- The English is aligned by sentence length. Where Maxwell begins a § elsewhere than the Latin (II.12–13, V.51–52, V.57–58, VI.6–7, VIII.11–12, IX.1–2, IX.8), that English goes with the Latin § it translates; II.24, V.20, V.51, V.56, V.58, VI.6, VI.7 and VIII.11 are aligned by hand (version 1.3). 12 groups have Latin only and 20 English only.
- Maxwell numbers §§ differently in II, VIII and IX. Those §§ are aligned as blocks; the English of a block is split among the Latin §§ by sentence length.
- Reuse: 4 of the 20 mentions of Grotius, Cicero and Seneca have no row. Three point to no passage (Allo.1, Cicero as a model of style; Prol.1, praise of Grotius; Prol.14, a definition in Papinian's words). VII.9 quotes Thucydides as Grotius does; the place in Grotius was not found. Two Grotius rows cite a whole chapter (V.55 II.1, VII.5 II.2) and stand on its first section.
- Divergences (version 1.4): 26, all against Grotius. 14 record one disagreement over I.1.10, the mark of a law of nature, each where Cumberland makes it. The §§ without English (the Dedication and the Alloquium) were not screened. Machine judgements, not checked by hand.
- Lists regenerated by `python3 tools/transcription/jbp_open.py cumberland-de-legibus-1672`.

## Heineccius, *Elementa iuris naturae et gentium* 1738 (version 1.5, 2026-12-30)

- (Closed 2026-12-29, version 1.4.) The 6 marks of doubt were read on crops of the Getty and Naples copies and resolved (`tools/transcription/fix_hei38.py`). Under the ink blot of scan 147 the Naples copy reads "ſaeuiunt: non" and "inferunt". The Hebrew of scan 198 is read "שבועות"; at this resolution the print could also read שבעות.
- (2026-12-29, version 1.4) The 16 glosses were read on the images of both copies. Six places had errors of the transcription, now corrected (I.100, I.116, I.238, I.257, I.357, II.129); in I.238 "δρα," was the catchword of p. 189. 11 are misprints of 1738 and stay as printed (I.35 only in the Getty copy). In I.293 the images do not settle "φερῶν" or "φερεῖν". List: `editions/heineccius-elementa-1738/provenance/open.json`, `greek` (the 11). The gloss of g134 still renders the misprint κλῆσιν literally; the note gives κτῆσιν.
- One cross-reference is not linked: II.203, note, "( §. CCXXXXV.)": no § of Liber II prints or takes the numeral. In 55 references the statement number after the numeral does not stand in the target §. List: `editions/heineccius-elementa-1738/provenance/numerals.json`, `xrefs`.
- The preface stands as one unit of 16 pages. The print has no paragraph indents.
- Reuse: 13 of the 54 mentions of Pufendorf and 18 of the 87 mentions of Grotius have no row in the same §. 28 of the 31 that cite *De iure naturae et gentium* have a row against the Latin of 1688. 9 citations to the § do not hold the point there (a wrong number, or the point outside the § as given): Grotius at I.18, I.71 (twice), I.349, I.389, I.390, II.206, II.208; *De iure naturae et gentium* at I.275. 88 of the 151 rows against *De iure naturae et gentium* are possible: lines of a third author that both quote.
- (Closed 2026-12-29, version 1.4.) The divergences against *De iure naturae et gentium* compare Heineccius's Latin with the Latin of 1688: 15 items in place of the 13 on Barbeyrac's French.
- Cost: three of the four Claude Opus divergence verifiers stopped at the usage limit after writing their files. All 55 verdicts are in; `agent_cost.py` may miss their last turns, so the $3.10 of step 5 may be low.
- Lists regenerated by `python3 tools/transcription/hei_greek.py --write`. It runs `jbp_open.py` and keeps the 11 misprints in the Greek list; `jbp_open.py` alone would list all 16 under the header of version 1.1.

## Grotius, *De iure belli ac pacis* 1646 (version 1.5, 2026-12-30)

- 47 glosses (41 units) note a reading of the Greek still in doubt: small, faint or worn letters of the Naples copy. Claude Opus read every doubted Greek line again on 600 ppi crops and glossed it anew (2026-12-30); misprints of 1646 are given with their right form in the notes. The Michigan copy on archive.org (645 px wide) is too small to help. List: `editions/grotius-de-jure-belli-1646/provenance/open.json`, `greek`.
- 103 marks of doubt on 71 pages are left in the transcription (274 on the scans used before J15; the old 324 counted the repeated scans): "[?]" 80, "[...]" 16, "[Hebrew]" 3, others 4; 4 in margin notes. Six Latin or Hebrew lines stay unsure after Claude Sonnet and Claude Opus (D020, D029, D030, D069, D094, D095). List: the same file, `doubt`; every line read again: `provenance/readings.json`.
- (Closed 2026-12-30, version 1.5.) Prol.42 ("it may be lawful to resist it" for "ne vi resistere liceat"): the print of 1738 reads so (archive.org rightsofwarpeace00grot, leaf 35; Claude Opus), as Liberty Fund does; the flag stays. II.20.20 reads "why it ought" in 1738 too (leaf 467).
- Reuse: 38 of the 205 mentions of Cicero or Seneca that name a work have no row, nor 77 of the 312 that name none (each mention and its verdict: `provenance/citations.json`). Claude Sonnet read the 128 with candidates; 39 rows were added (step C; Claude Opus checked 6, the rest have one reader). Without a row: 75 not found among the candidates (the reader often names the likely passage, e.g. *De beneficiis* 7.23 at III.1.13, *Pro Murena* 61–62 at II.20.21), 30 Seneca the Elder, whom the sources lack (25 not read), 6 general, 4 other.
- Lists regenerated by `python3 tools/transcription/jbp_open.py`.
- (version 1.5) The changes layer of 1631 and 1632 holds only places a reader read. Not read: 5,025 places the script took for OCR misreadings (6 of 80 controls differ: some 380, roughly 140 to 780, may differ; about $45 by Claude Sonnet); 170 single places (batches r32–r38 prepared, about $1.5); 50 confirmed places (58 of 100 prints differed where read; s22–s23 prepared); 36 places the crop cut short (s01–s04, whole pages, prepared; with s22–s23 about $3). 1631 is not read at 15 places read, 1632 at 28.
- (version 1.5) 67 items of the changes layer say the 1646 word may be a misprint (in no other Latin text of the collection, one letter from the earlier word). It is a hint: some are sound Latin (Macedonas, aspernenda, pigebat, acceperas). Several 1646 words look like letters that did not print ("d mesticas", "pe or", "ma oratus", "ins. licibus"); text.json keeps them without a mark of doubt.
- (version 1.5) 185 items of the changes layer rest on Claude Sonnet alone.
- (version 1.5) `provenance/citations.json` and `provenance/readings.json` are not described in docs/FORMAT.md.

## Pufendorf, *De officio* 1673 (version 1.6, 2026-12-30)

- The Elenchus keeps three marks of doubt. It is not in the edition.
- (2026-12-11, version 1.2) The 775 rows against *De iure naturae et gentium* rest on Barbeyrac's French of the revised Latin of 1688. Passages Pufendorf added in 1688 are later than *De officio*; the rows do not tell them apart. Only the Latin of 1672 would settle it, and the collection does not hold it. The source passages are Barbeyrac's wording, not Pufendorf's. (Settled 2026-12-28, version 1.5: below.)
- (2026-12-24, version 1.3) 764 of the 775 rows now name the § of the Latin of 1688 (`pufendorf-de-jure-naturae-1688`). That text reprints Frankfurt 1684: the passages later than *De officio* are the additions of 1684, not of 1688. (Version 1.5: the rows now tell them apart, below.) 11 rows stand on passages Barbeyrac took from *De officio* itself into his French and have no link.
- (2026-12-28, version 1.5) Each row against PUF34 names its earliest witness (`tools/transcription/off_earliest.py`), from the 1684 changes layer of `pufendorf-de-jure-naturae-1688`. Pufendorf 1672: 684 rows. Not found, a 1684 addition later than *De officio*: 2 (rows 1096 on II.4.3 and 1446 on II.2.2, where 1684 seems to draw on *De officio*). No witness: 78 (72 could not be placed in a § that has additions; 6 stand across an edge or on too few shared words). The layer's untuned error is 12%, so a row's witness is as good as the layer at its place. The table's `dating` note says so (`tools/source_dating.py`).
- (2026-12-30, version 1.6) The French layer (Barbeyrac, printing of 1756) is the page transcription, not corrected. The scan of vol. I lacks pp. 78-79: I.2.5 lacks its end and I.2.6 its beginning.
- (version 1.6) The French keeps 10 marks of doubt of its transcribers: I.4.3 (2), I.9.18 notes (2), I.13.3 notes, I.15.3 (2), I.15.7 (2), II.5.9. Not read on the scan.
- (version 1.6) Seven page numbers of the French stand out of sequence as transcribed: vol. I scans 61-64 ("ij", "lij", "iij", "liv" in the preface, probably lj-liv misread) and scan 160 ("80" after "77": the gap of pp. 78-79); vol. II scans 169-170 ("156", "160" after "158"). Not read on the scan.
- (version 1.6) Three line-end hyphens of the French stay unjoined where the transcription cannot tell a break from a printed hyphen.
- (version 1.6) The sentence alignment is by machine in 351 units. Readers re-aligned the 127 units where the machine's groups were wrong among the 198 it doubted; the other 280 units were not read. Barbeyrac's notes are not aligned with the Latin. The layer has no translation flags yet.

## Filmer, *Patriarcha* 1680 (version 1.0, 2026-12-30)

- The passage 1685 adds to II.1 (about three pages, on Grotius and the Digest) has no reuse rows, because rows point into the 1680 text. The 1680 text names Grotius only in Heylyn's letter.
- Filmer names no book or chapter of Bellarmine or Suárez. The places were found by vocabulary, four candidates a unit. All pairs with a parallel are "diverges". Claude Opus read 4 of the 12 divergences; the other 8 have severity 3 by rule. II.5 with *De laicis* VI.5 lost its only row at the check and is not a divergence item.
- Two renderings alter Suárez (II.4 with *De legibus* III.2.3): Filmer drops the "could" of "potuit ... habere", and the "illa" that ties "community" to the political community.
- 65 italic capitals keyed I where the print has J are corrected. Others may remain where the second keying (A41310) has the same I and no witness flagged it.
- Misprints kept as printed: "Suctonius", "whatfoever", and the Greek "χειταὶ" for "κριταὶ" (II.17).
- 1685 misnumbers p. 53 and pp. 102 to 111; the layer gives pages as printed. Two readings in the Greek of the 1685 margin are uncertain (p. 108: Ὁ or Ὡ, πᾶς or πῶς).
- The side titles are editorial: the items of the chapter lists. Neither print has side titles beside the text.
- The Chiswell setting of 1680 is a check witness, not a layer.

## Locke, *Two Treatises of Government* 1764 (version 1.0, 2026-12-30)

- The changes layer dates its items by the OCR of the films of 1694, 1698 and 1713. 126 items stay "after 1690": the OCR does not decide. The film of 1694 is poor (median 0.58 of words aligned); 36 of its verdicts are set aside. Samples read on the page images agree with the OCR dating (1694 20 of 20, 1698 30 of 30, 1713 15 of 15); the other dated items are not read.
- Three dropped words of 1690 (I §§ 86, 89) keep the doubt "both copies of 1690 read as 1764 (OCR)". They have no place in 1764 to crop.
- 6 of the 40 sampled changes of 1690 were not placed on the film and are not read.
- The *Works* of 1714 and the Christ's College copy with Locke's last corrections are not compared. Laslett's apparatus is in copyright.
- Two Hebrew words are misprinted in 1764 (I § 25 חרמשת, I § 27 דרמש) and stay as printed. The glosses give the intended forms.
- The Latin and French glosses are by Claude Sonnet and have no second reader. Locke does not name the source of the Greek gloss at I § 6 (1 Peter 2.13); the source is given from own knowledge.
- Divergences cover the First Treatise against Filmer only. The Second Treatise's answers to Filmer (chapter VI, of paternal power) are not screened.

## Sidney, *Discourses Concerning Government* 1698 (version 1.0, 2026-12-30)

- Bellarmine: the divergence pairs of reader stop 1 were given unit III.6 of `bellarmine-de-laicis-1620`, a paragraph of chapter III, not chapter VI (Bellarmine's book III, chapter 6, which Filmer quotes). They were made again with chapter VI and read by Claude Opus: 3 kept (I.6.2, I.10.1, II.5.1, all partly), 7 rejected. II.5.1 is kept at confidence 0.5, the threshold; it and the three other items at 0.5 are listed in `provenance/open.json` (`divergences`).
- 59 places of the quality check stay as keyed with a doubt: 25 where the two readings disagree (mostly f against long s, and italic letters), 7 where both are unsure, 11 where the only reading is unsure, 13 where the readers confirm the keyed text but are unsure. Three are notes the readers' crops did not show (II.21.2 "Tacit. Au.", II.30.5 "Pelit.", III.33.1 "Pat in parem"). List: `editions/sidney-discourses-1698/provenance/open.json`, `places`.
- Four illegible stretches in notes are supplied from West's text, not read on the scans: I.18.9 "Deut. 17", II.28.4 "Paruta" and "Guicciard", III.2.2 "1 Kings 21". The layer types them "letters supplied from the OLL text".
- An italic capital V that a reader took for U stays as the TCP keys it (6 places). The 1698 italic has both forms.
- Section I.15 has no heading in 1698, and the Table skips it. The unit I.15.1 begins after the notice of two pages wanting, where the margin of p. 35 reads "Sect. 15."
- The filmed copy (Huntington) has the errata corrected in ink. Erratum E3 (II.24.46): under the ink the print seems to read "...quir'd"; the TCP keys "required". Erratum E6 (III.7.10): the erratum names l. 3; the words stand in l. 5. Erratum E1: the TCP keys lowercase "numbers" where the erratum quotes "Numbers".
- The preface is printed in italic with the names in roman. The edition keeps the TCP's marking of the contrasting letter, so the names show in italics. One reader saw the title page's "Published from an Original Manuscript of the Author." in italic; it stays roman, as keyed. List: `open.json`, `pref`.
- Livy, whom Sidney quotes most, is not in the collection. Tacitus is there only in the *Germania* and *Annals* I (`tacitus-latin`), which were not screened.

## Tyrrell, *Patriarcha non monarcha* 1681 (version 1.0, 2026-12-30)

- 19 places stay as the TCP text has them: 12 gaps (◊) and 7 words, where the gutter hides the letters or the readers disagree. The readings are in the corrections notes. A better copy of the 1681 print would settle them.
- Misprints kept with a note: C4.33 ἀβύστατα for ἀσύστατα; the errata's "p. 223" for p. 233. C4.68 "Bertulsh" for Bertulph rests on one uncertain letter (the OLL text reads "Bertulth"). The Greek of *Politics* V.10 (C3.4) takes the reading of the Claude Opus check, which was not sure of every accent.
- 6 errata are not placed: e001.1, e055.1, e055.2, e069.2, e073.1, e094.3. The reasons are in `layers/errata.json`. The 12 errata the editor placed have no second reader.
- Filmer: f006 (a tract, p. 60) has no row; no candidate page holds it. C2.8 cites "p. 155", a page no Filmer text has. The screen kept 156 rows of 12 matched words or more without a reader. The divergence comments are Claude Opus judgements, not checked by hand.
- Pufendorf: C4.27's "Lib. IV. Cap. 7" is read as Lib. VII. Cap. 4. The four translation rows from VII.4.11 and VII.4.14 (step E) were found and read by the editor alone. One sentence renders words of Lund 1672 that the 1684 revision dropped.
- Hobbes: *Leviathan* is named without a place. *De cive* 5.6 and 6.17 (C4.89) is not in the collection. No row has been run against `hobbes-leviathan-1651`.
- Cumberland: Tyrrell names no place, and the screen found no shared wording.
- The citation rows (step C) have one reader, Claude Sonnet.

## Hobbes, *Leviathan* 1651 (version 1.0, 2026-12-30)

- The text is the TCP keying of the Head issue (the Yale copy). Gaps the keyers left are filled from the 1909 reprint where it fits the letters read (283). The reprint modernizes u/v and i/j, so a filled letter may follow its spelling, not the print's.
- Two press states: at 7 places the Smithsonian copy differs from the filmed Yale copy (pp. 108, 200, 307, 354, 374; lines reset). The keyed copy's reading stands; the other state is listed in `provenance/PLAN.md`. Other copies were not collated.
- 45 readings on the scans are marked not sure (19 of them Greek), and the engraved title page reading is not sure in two stops. Two margin notes were not found on the scans by either reader (III.33.9, IV.46.11).
- Seven errata were placed by page and line on the OCR of the film (pp. 100, 139, 206, 234, 268, 276, 285).
- The 31 margin notes the print marks with an asterisk have no asterisk in the text: the keyers did not key them.
- The table of chapter 9 has a paragraph a box; the depths of the boxes are not shown.
- The Bear and Ornaments issues were compared by OCR spelling counts only.
- Leviathan's answer to Bellarmine's *De summo pontifice* (III.42) and its use of Suárez's *De concursu* (I.8.27) have no rows: neither work is in the collection. Leviathan I.13-16 rework Elements I.14-19 (De Corpore Politico), which is not a source text.
- Other editions name Hobbes or Leviathan about 680 times (Cumberland 359, Pufendorf DJN 223, Thomasius 14, Heineccius 12, Tyrrell 12); none has rows pointing to this edition yet.

## Vattel, *Le droit des gens* 1773 (version 1.27, 2026-12-30)

- The layer "1773 changes" compares 1773 with the Carnegie facsimile of 1758 (Washington 1916), not with a copy of 1758. The Leide edition of 1758 (`ledroitdesgensou00vatt`, OCR yes) was not compared. The editor of 1775 says the 1773 text follows Leide. A test: read Leide at the layer's 388 places and see which side 1773 takes.
- 119 clear slips of the press in 1773, where 1758 has the right word, are not items (`provenance/changes-1758.json`, `misprints1773`). text.json keeps them. The 1773 pages were not read again, so some may be slips of the transcription. 35 rest on the OCRs of 1758 alone.
  - Non-words (36): I.42 "amélioer"; I.98 "commuue"; I.169 "injuses"; I.174 "généralelement"; I.176 "chiméque"; II.32 "engagamens"; II.58 "ouvrge"; II.70 "prétentention"; II.162 "discution"; II.191 "allianees"; II.196 "couronnne"; II.209 "fourehes"; II.306 "emsemble"; II.330 "pénipotentiaires"; II.339 "partiqués"; II.351 "perens"; III.15 "cnt"; III.18 "premere"; III.104 "saroit"; III.105 "grader"; III.124 "partiqué"; III.145 "viellards"; III.178 "meutrier"; III.187 "supris", "souvarain"; III.197 "propiété"; III.223 "entrependre"; III.285 "proété"; III.290 "caupables"; IV.10 "intéiêts"; IV.68 "solennnellement"; IV.74 "minitres"; IV.84 "pourrroit"; IV.86 "appportent"; IV.92 "arbitaire"; IV.93 "partique".
  - Agreement (14): I.13 "il"; I.52 "Le"; I.88 "le"; I.176 "le"; II.66 "il"; II.209 "elle"; II.307 "le"; III.23 "elle"; III.46 "leur"; III.63 "leur"; III.228 "le"; IV.10 "état"; IV.11 "le"; IV.117 "le" (1758 plural each time).
  - Doubled words (14): I.144 "sont"; I.148 "plus"; I.295 "en", "de"; II.96 "occuper"; II.111 "même"; II.143 "&"; III.46 "de"; IV.12 "qui"; IV.50 "fraude"; IV.66 "France"; IV.85 "la"; IV.107 "qui"; IV.115 "ce".
  - Other slips (54), 1773 with 1758 in brackets: Pref.3 le (de); Prelim.19 qu (qui); I.69 par (pas); I.133 publi-bliques (publiques); I.139 le (la); I.146 de (des); I.146 n4 33 (35); I.150 il (ils); I.156 attire (attirent); I.171 re (none); I.172 da (de); I.183 pas (par); I.190 il (ils); I.285 prendre (perdre); II.37 neté (none) and drops "entre"; II.58 il (ils); II.62 par (pas); II.117 supporter (supposer); II.128 commodité (incommodité); II.149 les (none); II.175 par (pas), commencer (commercer); II.202 ce (se); II.211 particulier (particuliers); II.221 qu'il (none); II.249 partie (patrie), du (des); II.268 par (pas); II.277 compris (compromis), par (pas); II.297 juger (Juges); II.299 de (le); II.309 tout (tous), incomparable (incompatible); II.310 aux (au); II.326 aimable (amiable); II.329 le (la); II.330 ce (de); III.4 de (le); III.30 violence la (la violence); III.31 juste (justes); III.35 ou (on); III.36 termes (terres); III.60 honneurs (horreurs); III.143 partie (Patrie); III.151 du (de); III.209 ce (ces); III.276 qu'il (qui); III.287 que (none); IV.22 prr (par); IV.42 pas (par); IV.74 part (par); IV.101 pas (par).
- III.190 "außi" and II.1 "verißimum": ß stands for long s and s in the transcription. text.json keeps them.
- 17 items say the 1773 reading may be a slip of the press. They need the 1773 pages. 63 items rest on the OCRs of 1758 alone; in a sample of 25 such places, 3 were no change. Reading those 63 on the 1758 pages would cost about $0.3.
- 15 places left unsettled. Readers unsure: I.171 "coupable"; I.190 n2 "75. 76"; II.40 "rang"; II.160 "dans"; IV.68 "son intérêt & celui de son"; IV.110 n3 "M. DE BYNKERSHOEK". A letter not read: II.207 "ma-gistrats". OCR words not known: I.50 "muni"; I.104 "peage"; I.165 "longueur"; II.244 "impotheque"; II.249 "prevale"; II.273 "tumerlan"; IV.42 "de"; IV.84 "77".
- Not compared: 62 places at the first or last word of a part; 247 places where one OCR alone differs; section titles and side titles; 1758 text that 1773 drops whole outside the aligned parts.
- III.155 n6 (Greek, Plutarch) is present in 1758, p. 127. The reader was not sure whether 1758 reads σῇ or τῇ, and ἡμῶν or ἡμῖν. Not an item.
- 11 continuations of notes the first items give as added are marked whole because no OCR of 1758 has them. No reader looked for them: Prelim.6 n1, I.50 n2, I.154 n3, I.242 n1, II.58 n1, II.64 n1, III.150 n1, III.155 n4, IV.101 n3, IV.124 n1, IV.125 n1.
- `tools/convert_vattel_1773.py` was not run: the working edition is outside this repository. `tools/transcription/vat_1758.py mark` writes the record into its data.json. It was tested on stand-ins made from the viewer, in both numberings of the notes.

## Vattel, *Essai sur le fondement du droit naturel* and *Dissertation* 1747, *Dialogue* 1765 (version 1.8, 2026-12-30)

- The layer "1863 reprint" compares 1747 with Pradier-Fodéré's reprint (Paris 1863), the text Liberty Fund's English translates. 1863 reprints the Paris text of 1838 (d'Hauterive; Hoffmanns 1835 and 1838). Whether Vattel revised the Essai after 1747 is not known, nor which print first made the changes. The texts of 1838 and the prints between 1747 and 1838 were not compared.
- Three words of the base may be slips of the 1747 transcription: "présérer" (E.26), "disférens" (Diss.14) and "a plupart" (Diss.14; 1863 "La plupart"). The layer lists them as 1863 changes. They were not checked against a page image of 1747, because the PDF is not in `work/`. The Essai was compared with the Zürich copy, so "présérer" may be as printed.
- E.29, the note on Wolff: 1863 prints "p. ," with no figure where 1747 has "p. 1." (two OCRs; the third reads "p. I,"). Not an item.
- Not found: changes that all three OCRs misread in the same way. Not read: the 187 places the vote took for spelling or one OCR's error, 9 places taken for noise and 1 at the edge of a part. Punctuation is not compared, so an addition can sit before a comma that 1863 drops ("talens et, leurs travaux", Diss.13).
- Pradier-Fodéré's notes (P. P. F., pp. 38, 45–46) are left out of the layer.
- `tools/check_edition.js` reports 30 page mismatches and 5 HTML mismatches in Dial units (Dial.21, 26, 34, 44 and 48 open with a paragraph mark). They predate 1.7. `tools/check_all.sh` builds the data without the Amusemens, so it has no Dial units.
- `tools/link_editions.py` was not run.

## Burlamaqui, *Principes du droit politique* 1751 (version 1.4, 2026-12-30)

- The 8 citation rows (step CG) point to the Latin Grotius and Pufendorf. Burlamaqui read them in Barbeyrac's French.

## Hutcheson, *An Inquiry into the Original of our Ideas of Beauty and Virtue* 1726 (rank 18, version 1.1, 2026-12-30)

- The variants layer gives the readings of 1725, 1729, 1738, the *Alterations and Additions* (1726), the errata of 1726 and the Corrigenda of 1738. Leidhold's 1,220 items are checked against seven copies on archive.org, and 17 changes he does not record are added (1,237 items). 1,382 of his 1,640 claims rest on the OCR; Claude Opus read 25 of them on the page and found no error.
- 132 items rest on Claude Sonnet's reading alone. Against Claude Opus his word error was 1 in 30 (t120). About 4 errors may remain among the 132.
- Five items are unconfirmed: Claude Sonnet reads otherwise and Claude Opus did not check. n0038 (Pref.14: 1729 and 1738 print the 1726 paragraph with "first" for "former", then a paragraph "In this Third Edition" or "In this Edition"; the ECCO film of 1738 has the D1 wording where Leidhold gives D3 "the later Editions"); n0057 (I.1.7: 1729 "Wines to which"); n0836 (II.3.15: 1738 "a natural Instinct"; p. 198 not read); n0938 (II.5.2: 1738 "Interests"); n1038 (II.6.3: 1725 "Sect. 5.", Leidhold "4"). Also n0937 for D1: the Boston copy reads "a Multiplicity", Leidhold "Maultiplicity". One Claude Opus page each settles them.
- 15 claims are not compared: n0002 (title page, 1725), n0039 (1738 Contents), n0223 and n0641 (1738 article numbers), n0542 (the marginal heading "Nature", 1729 and 1738), n0839, n0875, n1005, n1024 (1725: not on the pages shown), n1077 (1729 "ver."), the D2 claims, and n0901's claim on the 1726 print.
- No copy of D2 was available. n0773 (II.3.11, the formulas D2 and D3 omit) and n0735 (II.3.7, the Corrigenda entry D2 "wrongly corrects") are checked for D3 only; the Toronto copy's Corrigenda have "p. 179. l. 26. for VII. r. VIII.". n0937's D2 readings are not compared.
- n0901 (II.4.4, note): the text reads "Par. 2", as the errata of 1726 correct it ("P. 210. in the Reference, r. Par. 2."). Leidhold says the 1726 print has "1". The base's misprints should stay as printed. The 1726 page (Boston copy, p. 210) settles whether text.json should read "1".
- n0220 (I.3.6): Leidhold's note gives the note 1738 adds with "Ethic. Nicom. I. ro."; the print has "l. 10.". The item says so. text.json is unaffected.
- 64 margins of 1729 (33) and 1738 (31) are not compared past their first page: the paragraph runs on, and the later titles were not read (59 none, 5 the first only). With both pages, Claude Opus would cost about $2.01 (134 images); with the next page alone, about $1.00.
- 11 places where the OCR of 1725, 1729 or 1738 differs from the 1726 text were not read: c031, c032 (1725, II.5.5), c047 (1729, I.6.8), c060 (1729, II.2.11), c062–c064 (1729, II.3.11, the formulas), c079 (1729, II.7.13), c085 (1738, I.5.2), c098 (1738, II.2.9), c104 (1738, II.3.11).
- 1729 and 1738 recast the openings of II.2.3–II.2.7, II.3.1, II.3.10 and II.3.11; the page table finds their pages from the words that follow. Article II.2.8, which 1729 and 1738 omit, has no page there.
- Changes of punctuation, spelling, capitals and contractions alone were not sought: for example, 1738 adds commas after "how" and "Love" (II.6.3), prints "Affections disinterested." (II.2.2) and spells "Simile" (I.4.3).
- Rows of other editions on words the other editions change (script count; those editions not edited): the System, 4 of 16 rows on the Inquiry: 10000, 10014 (1725; n0036, n1120), 10002 (1738; n0023), 10007 (1738; n0773, checked for D3 only). The Burnet letters, 7 of 19: 8002, 8004, 8006, 8007, 8010, 8013, 8018 (1725: 6, 1729: 6, 1738: 7, the Alterations: 8010, the errata of 1726: 8013). All their items stand as Leidhold gives them, except n0773 (D3 only).
- The errata of 1726 stay in the one layer, as Leidhold's "B [Errata]" claims.
- The layer's struck readings: otherTag is "other ed." and otherLater is not set, since most readings are of 1725, before the base; readings of 1729 and 1738 are struck too. Some of Leidhold's readings describe the print instead of giving its words; three were kept out of the inline readings by keyword (n0052, n0148), and others may remain.

## Collection

- (Closed 2026-12-14, `wolff-jus-gentium-1749` 1.4.) The two Wolff tables both numbered rows from 0: 344 duplicate ids. The *Institutiones* rows now have ids 2000–2343. A link that cited one of the old ids 0–343 for an *Institutiones* row now opens the Grotius row. The check had printed only its first 40 problems, all duplicates; it now counts each kind first. Behind the duplicates it found 807 viewer errors (fixed in `go()`) and 3 Vattel rows on a heading unit (removed, `vattel-1773` 1.20).
- Citation graph (2026-12-31): 397 checked citation rows are written in 20 editions (step CG, `tools/transcription/cg_rows.py`). 173 more are checked but not written (`work/cite_graph/rows/`). Wolff *Jus gentium* 75: `work/mdz_jg_manifest.json` is missing, and a rerun of the converter drops the MDZ page numbers. Burlamaqui 1747 28 and Vattel 1773 15: the converters' source folders are not on this machine. Editions open in other jobs 55: Grotius DJBP 17, the Suárez editions 29, Millar *Ranks* 7, Bellarmine *De potestate* 2.
- Citation graph: only the citations between editions (471) and a sample (398) of the full plan (1,511) are read. Most rows have one reader, Claude Sonnet: 220 of the 340 between editions. In the sample, Claude Opus read 132 again and gave the same verdict at 115. It read 32 of the 33 unsure cases again: 9 hold, 3 nearby, 14 not, 6 still unsure. R1147 has no reading. The sample ends at holds 253, not 103, nearby 27, unsure 14, note 1.
- `institutes-latin` (The Latin Library) numbers and merges the paragraphs of a title its own way (2.1 has pr–14; standard 2.1.39 is its 2.1.13). 62 citations of a numbered § resolve to the whole title.
- `cicero-latin`: the *Tusculanae*, *De natura deorum* and *De inventione* mark sections only. 43 chapter citations are not placed.
- `wolff-philosophia-practica-1738` is part 1 of the *Philosophia practica universalis*. 20 citations of parts 2 and 3 are not placed.
- Not in the collection: the commentaries on the Roman law and on Thomas (Baldus, Bartolus, the Gloss, Cajetan, the expositors of Thomas and others; 85 citations, no row) and Tacitus's *Histories* (45).
- Citation graph: Seneca's old chapter numbers (*De ira*) and letter numbers are not mapped. Ambrose's *De officiis* is in places read as Cicero's.
- check_edition fails at HEAD, before the citation rows, for `pufendorf-de-statu-imperii-1667` (html of all 109 units) and `burlamaqui-droit-politique-1751` (chap, para, margin, html, citedBy and pages of the units; notes of P4.2.9), as for `vattel-essai-1747`.
