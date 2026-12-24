# Triage of the open problems (2026-12-24)

Source: `docs/OPEN_PROBLEMS.md` as of 2026-12-23 (391 lines, 274 items in 36 sections). Item numbers: section.item, in the order of the file (section 1 is Pufendorf, *De jure naturae et gentium*; section 36 is the closed Collection entry). Nothing in the repository was changed.

Classes. A: closable with what is in work/ or the repository. B: closable with a source reachable from here (archive.org; checked by its search and metadata APIs on 2026-12-23 and 2026-12-24). C: needs the user's decision. D: not closable. E: closed. E-pending: being closed now by another job (the second reading of the translation flags; the links from the Barbeyrac tables to the Latin DJNG; the viewer's heading units).

Costs: Claude Sonnet $0.6 and Claude Opus $2 for a reader agent of 100k tokens; a small agent (under 50k tokens) at half that. A page crop of a few lines is taken at about 400 tokens, a full page at about 1,600.

## Counts

| Class | Items |
|---|---|
| A | 101 |
| B | 38 |
| C | 54 |
| D | 74 |
| E | 1 |
| E-pending | 6 |
| All | 274 |

## Items

| # | Section | Item | Class | Job | Reason or plan |
|---|---|---|---|---|---|
| 1.1 | Pufendorf, DJNG 1688 | The English layer's Latin spans were cut on ... | A | J05 | Script: split I.3.11, IV.8.11, V.4.7 afresh, realign them, and requote the 70 units' flags on the corrected Latin, after the flags job. |
| 1.2 | Pufendorf, DJNG 1688 | Frankfurt 1694 is not checked. Simons calls it ... | D |  | No scan of Frankfurt 1694 on archive.org (searched again). The other sites refuse this session. |
| 1.3 | Pufendorf, DJNG 1688 | The 1684 additions are not marked. A collation ... | A | J05 | Script: collate the text with the Lund 1672 OCR on disk (work/djng/ocr/bpl1672.json) and write the 1684 additions as a variants layer. |
| 1.4 | Pufendorf, DJNG 1688 | 17 marks of doubt remain: I.4.2, II.3.3 (two), ... | B | J05 | No second copy of 1688. Read the 17 places in Lund 1672 and Frankfurt 1706 (archive.org page images) beside the 600 ppi crops on disk. |
| 1.5 | Pufendorf, DJNG 1688 | Readings applied with a doubt in the reader's ... | B | J05 | The same reading as the marks of doubt: 11 places in 1672 and 1706 beside the 1688 crops. |
| 1.6 | Pufendorf, DJNG 1688 | The 14 στ ligatures were looked at once ... | A | J05 | Crops of the 14 places at 600 ppi from the scan on disk. One Claude Opus reader. |
| 1.7 | Pufendorf, DJNG 1688 | The reuse tables of other editions that point ... | E-pending |  | Being fixed now by another agent (links from the Barbeyrac tables to the Latin units). |
| 1.8 | Pufendorf, DJNG 1688 | The viewer does not show heading units: Kennett's ... | E-pending |  | Being fixed now by another agent (the viewer to show heading units). |
| 1.9 | Pufendorf, DJNG 1688 | 2,069 translation flags from one reading (Claude Sonnet). ... | E-pending |  | Translation flags read once: the second reading is running. |
| 1.10 | Pufendorf, DJNG 1688 | Kennett's footnote calls and notes are paired per ... | A | J05 | The 1749 page images are on disk (work/djng_en/img/K49). Claude Opus reads the 11 pages of the 5 notes and 12 calls. |
| 2.1 | Hutcheson, Correspondence and Occasional Writings | Liberty Fund's table of contents and its copy ... | D |  | Liberty Fund's volume is not in the OLL S3 key list. The London Journal of 1724-25 and the manuscripts are not on archive.org. |
| 2.2 | Hutcheson, Correspondence and Occasional Writings | The Dublin Weekly Journal copy (Oxford, Google scan) ... | D |  | archive.org has only the one Google scan of the Dublin Weekly Journal (searched). |
| 2.3 | Hutcheson, Correspondence and Occasional Writings | Misprints of the prints are kept as printed ... | C |  | Keep the print's misprints as printed (the collection's rule), or add an emendation layer? |
| 2.4 | Hutcheson, Correspondence and Occasional Writings | The Glasgow prints of 1750 and 1772 and ... | C |  | Scope: record the readings of the posthumous prints (Glasgow 1750 and 1772, London 1774)? Their OCR is on disk; about $3. |
| 2.5 | Hutcheson, Correspondence and Occasional Writings | The Mandeville rows rest on archive.org's uncorrected OCR ... | B | J06 | Download the cited pages of the 1725 Fable (archive.org, about 12 leaves). Claude Sonnet transcribes the passages, Claude Opus checks them, a script corrects MAN25 and the 15 rows. |
| 2.6 | Hutcheson, Correspondence and Occasional Writings | The Inquiry rows link to the second edition ... | A | J06 | The Inquiry edition's variants layer gives Leidhold's 1725 readings. A script marks the 19 rows whose words differ in 1725. The 1725 film (archive.org) confirms. |
| 2.7 | Hutcheson, Correspondence and Occasional Writings | In the Burnet letters' table to itself, each ... | A | J35 | Viewer: show the row's family label on the link button of a table to itself. Shared file. |
| 2.8 | Hutcheson, Correspondence and Occasional Writings | The 26 glosses were not checked by hand. ... | A | J08 | Gloss check (26 glosses). |
| 2.9 | Hutcheson, Correspondence and Occasional Writings | tools/link_editions.py was not run. | A | J01 | Shared fix: run tools/link_editions.py once it keeps the links set by passes. |
| 3.1 | Suárez, De legibus, Defensio fidei, De triplici virtute | The English layer is the Carnegie translation (1944) ... | D |  | No Coimbra 1621 print on archive.org (searched). A flag cannot tell the two prints apart without it. |
| 3.2 | Suárez, De legibus, Defensio fidei, De triplici virtute | The alignment is by machine. 30 groups drawn ... | D |  | Alignment by machine is a limit of method. Lect.3 has no English in Carnegie. |
| 3.3 | Suárez, De legibus, Defensio fidei, De triplici virtute | 306 translation flags from one reading (Claude Sonnet), ... | E-pending |  | Translation flags read once: the second reading is running. |
| 3.4 | Suárez, De legibus, Defensio fidei, De triplici virtute | The words the translators supply stay in their ... | C |  | Editorial: keep the translators' supplied words in square brackets, or mark them as a layer? |
| 3.5 | Suárez, De legibus, Defensio fidei, De triplici virtute | Units with n "0" in a section (XIII.4.0, ... | A | J35 | Format and viewer: a label and cite form for units before § 1 (§ 0). Shared files. |
| 3.6 | Suárez, De legibus, Defensio fidei, De triplici virtute | Transcription: the flags quote two word breaks left ... | A | J24 | Script screen for split and joined words against the Latin vocabulary of the collection; Claude Opus reads the candidates on crops of the scans on disk (LEG12, DFI13, TRV21). |
| 4.1 | Pufendorf, Jus feciale divinum 1695 | The English layer is Dorrington's translation (1703) as ... | A | J04 | The 389 film images and the Tesseract boxes are on disk. Claude Sonnet reads the 1,200 differences on line crops; Claude Opus checks the proposed slips. |
| 4.2 | Pufendorf, Jus feciale divinum 1695 | The 1703 page breaks are placed from the ... | A | J04 | Crops of the first lines of the 283 unread pages and of leaf 221 from the images on disk. Claude Sonnet reads, Claude Opus checks the disagreements. |
| 4.3 | Pufendorf, Jus feciale divinum 1695 | Lect and Tit have no English. Dorrington's Advertisement ... | D |  | Dorrington translates neither Lect nor Tit. The Advertisement is his own text. |
| 4.4 | Pufendorf, Jus feciale divinum 1695 | The alignment is by machine. Dorrington leaves out ... | D |  | Alignment by machine is a limit of method. The omitted clauses have no English in the print. |
| 4.5 | Pufendorf, Jus feciale divinum 1695 | 279 translation flags from one reading (Claude Sonnet), ... | E-pending |  | Translation flags read once: the second reading is running. |
| 5.1 | Mackintosh, four writings | One Liberty Fund volume is four editions, one ... | D |  | Winch's introduction is the modern editor's matter, which the collection leaves out. |
| 5.2 | Mackintosh, four writings | The Discourse is the second edition (1799), not ... | B | J09 | Download the 1800 film leaves (archive.org, about 80). Tesseract and a script collate 1800 with 1799; Claude Opus reads the differences, notes 4 and 12 and the Greek of note 23 on crops. |
| 5.3 | Mackintosh, four writings | The Discourse text is the keyed reprint of ... | D |  | A difference both OCRs miss is a limit of method. "id que" is decided on the print. |
| 5.4 | Mackintosh, four writings | The Letter has one copy (the ECCO film). ... | B | J09 | One copy only. Read the film images where the OCR fails (28 leaves on disk, the rest on archive.org): Claude Sonnet, then Claude Opus. |
| 5.5 | Mackintosh, four writings | The Vindiciae keeps the print's misprints ("Tune" for ... | B | J09 | The French (25 runs, about 30 pages) read letter by letter by Claude Opus on crops; 22 of the leaves are on disk, the rest on archive.org. The misprints stay by rule. |
| 5.6 | Mackintosh, four writings | The State of France takes the title the ... | A | J09 | A second reading of pp. 519-522 by Claude Opus on the 4 images on disk. |
| 5.7 | Mackintosh, four writings | The Montesquieu rows cite book and chapter only: ... | B | J09 | Script: page leaves from the djvu.xml of the 1749 Montesquieu; the London 1789 Price is on archive.org (ECCO film) for the Price rows. |
| 5.8 | Mackintosh, four writings | The 85 glosses were not checked by hand. ... | A | J08 | Gloss check (85 glosses) and the 11 source labels by script. |
| 5.9 | Mackintosh, four writings | Writers Mackintosh quotes who are not in the ... | C |  | Scope: add the writers Mackintosh quotes (Calonne, Mirabeau, Rousseau, Helvétius, Milton, Bacon, Lucan) as source texts? |
| 5.10 | Mackintosh, four writings | tools/link_editions.py was not run. | A | J01 | Shared fix: run tools/link_editions.py once it keeps the links set by passes. |
| 6.1 | Kames, Principles of Equity 1778 | The base is 1778 (Liberty Fund's copy text, ... | D |  | No copy of 1760 on archive.org (searched). |
| 6.2 | Kames, Principles of Equity 1778 | Lobban's text follows a later printing in many ... | B | J11 | Download the pages of the 480 places (archive.org films). Claude Sonnet reads line crops, Claude Opus checks the proposals. |
| 6.3 | Kames, Principles of Equity 1778 | Kames's Latin is kept as printed where the ... | C |  | Keep the print's misprints as printed (the collection's rule), or add an emendation layer? |
| 6.4 | Kames, Principles of Equity 1778 | Four of Lobban's variant notes sit on a ... | A | J11 | Script: map Lobban's page references to units by the XML's page marks; put the four heading notes on the heading units once the viewer shows them. His essay notes are editor's matter and stay out. |
| 6.5 | Kames, Principles of Equity 1778 | Four pages are placed between their neighbours for ... | B | J11 | Read the first lines of the four pages on their film images (archive.org). |
| 6.6 | Kames, Principles of Equity 1778 | The Sketches table shows the Sketches of 1788 ... | D |  | The collection holds the later editions of those books. The dating headers say so. |
| 6.7 | Kames, Principles of Equity 1778 | The 410 glosses were not checked by hand. ... | A | J08 | Gloss check (410 glosses) and the 5 source labels by script. |
| 6.8 | Kames, Principles of Equity 1778 | The writers Kames cites most (Stair, Dirleton, Fountainhall, ... | C |  | Scope: add Stair, Dirleton, Fountainhall, Voet, Bacon or the English reports as source texts? |
| 6.9 | Kames, Principles of Equity 1778 | tools/link_editions.py was not run. | A | J01 | Shared fix: run tools/link_editions.py once it keeps the links set by passes. |
| 7.1 | Kames, Sketches of the History of Man 1788 | The base is 1788 (Liberty Fund's copy text, ... | A | J03 | Script: collate the keyed TCP text of 1774 (Dublin reprint, on disk) with 1788 and write the readings as a layer. 1778 is checked in J10. |
| 7.2 | Kames, Sketches of the History of Man 1788 | The check text of 1774 is the Dublin ... | B | J10 | Download the OCR of the Edinburgh 1774 vol. 2 and 1778 vols. 1-4 films (archive.org, each under 5 MB). A script checks Harris's items; Claude Opus reads the disagreements. |
| 7.3 | Kames, Sketches of the History of Man 1788 | The two 1788 copies differ at two places ... | B | J10 | Script: compare the two 1788 OCRs where both read words; Claude Opus reads the candidates on page images from archive.org. |
| 7.4 | Kames, Sketches of the History of Man 1788 | II6.2 (a note): the word "by" stands only ... | D |  | Decided on the print: the word stands only as the catchword. |
| 7.5 | Kames, Sketches of the History of Man 1788 | A slip of the XML that both OCRs ... | B | J10 | Script screen for words where f and long s give two words; Claude Opus reads them on page images from archive.org. |
| 7.6 | Kames, Sketches of the History of Man 1788 | Kames's quotations keep the spelling of 1788, its ... | C |  | Keep the print's misprints as printed (the collection's rule), or add an emendation layer? |
| 7.7 | Kames, Sketches of the History of Man 1788 | Three statements in Harris's notes are not read ... | A | J10 | Place the 12 items and resolve the 3 statements by hand in ksk_data.py. |
| 7.8 | Kames, Sketches of the History of Man 1788 | Vol. II p. 439 and vol. IV p. ... | B | J10 | Read the first lines of the two pages on their images (archive.org). |
| 7.9 | Kames, Sketches of the History of Man 1788 | The glosses were translated on the text before ... | A | J08 | Gloss check (159 glosses); a French screen by Claude Sonnet for passages the vocabulary screen missed. |
| 7.10 | Kames, Sketches of the History of Man 1788 | The writers Kames draws on most (Montesquieu, Hume, ... | C |  | Scope: add Montesquieu, Hume, Robertson and the others as source texts? Hume and Montesquieu are reachable (ECCO-TCP; archive.org OCR on disk). |
| 7.11 | Kames, Sketches of the History of Man 1788 | tools/link_editions.py was not run. | A | J01 | Shared fix: run tools/link_editions.py once it keeps the links set by passes. |
| 8.1 | Kames, Elements of Criticism 1785 | The base is 1785, not 1762 as the ... | A | J03 | Script: collate the keyed TCP text of 1762 (on disk) with 1785 as a layer of the readings of 1762; add Jones's 17 notes to it. |
| 8.2 | Kames, Elements of Criticism 1785 | Jones corrected "printer's errors" and gives no list. ... | D |  | Finding Jones's other silent corrections needs a reading of every page against the images. Limit of method. |
| 8.3 | Kames, Elements of Criticism 1785 | Slips of the 1785 print and Kames's misquotations ... | C |  | Keep the print's misprints as printed (the collection's rule), or add an emendation layer? |
| 8.4 | Kames, Elements of Criticism 1785 | Readings decided on the page image: | B | J29 | Claude Opus reads the five places again on page images from archive.org. |
| 8.5 | Kames, Elements of Criticism 1785 | A slip of the XML that the two ... | D |  | A slip all witnesses missed is a limit of method. |
| 8.6 | Kames, Elements of Criticism 1785 | Compounds are hyphenated or joined as the XML ... | A | J03 | Script: take the form of each divided compound from the 1762 TCP text. |
| 8.7 | Kames, Elements of Criticism 1785 | The glosses were translated on the text before ... | A | J08 | Gloss check (325 glosses); Claude Sonnet glosses the rest of the Quintilian passage. |
| 8.8 | Kames, Elements of Criticism 1785 | The index is one unit per letter. Its ... | A | J29 | Script: link the index's page references to units by the 1785 page breaks. |
| 8.9 | Kames, Elements of Criticism 1785 | Kames's later books repeat passages of this one. ... | D |  | By design: the later books hold the rows, and the viewer lists them as "Reused in". |
| 8.10 | Kames, Elements of Criticism 1785 | tools/link_editions.py was not run. | A | J01 | Shared fix: run tools/link_editions.py once it keeps the links set by passes. |
| 9.1 | Kames, Historical Law-Tracts 1792 | The base is 1792 (Liberty Fund's copy text, ... | A | J03 | Script: collate the keyed TCP text of 1758 (on disk) with 1792 as a layer; 1761 from its archive.org OCR. No scan of 1776 exists. |
| 9.2 | Kames, Historical Law-Tracts 1792 | No scan of 1776 was found. Harris's readings ... | D |  | No scan of 1776 on archive.org (searched). |
| 9.3 | Kames, Historical Law-Tracts 1792 | Slips of 1792 itself stay as printed, among ... | C |  | Keep the print's misprints as printed (the collection's rule), or add an emendation layer? |
| 9.4 | Kames, Historical Law-Tracts 1792 | A slip of the XML that the 1792 ... | D |  | A slip all witnesses missed is a limit of method. |
| 9.5 | Kames, Historical Law-Tracts 1792 | Five hyphens at a line end of the ... | A | J03 | Script: take the five forms from the 1758 TCP text where Kames did not revise. |
| 9.6 | Kames, Historical Law-Tracts 1792 | The contents of 1792 (two pages without numbers) ... | B | J29 | Download the two contents pages from the 1792 film. Claude Sonnet transcribes, Claude Opus checks. |
| 9.7 | Kames, Historical Law-Tracts 1792 | Variant T3~8, a note of 1758 and 1761, ... | B | J29 | Read p. 318 on its image. T3~8 has no place in 1792 and stays unplaced. |
| 9.8 | Kames, Historical Law-Tracts 1792 | The glosses were translated on the text before ... | A | J08 | Gloss check (212 glosses). |
| 9.9 | Kames, Historical Law-Tracts 1792 | tools/link_editions.py was not run. | A | J01 | Shared fix: run tools/link_editions.py once it keeps the links set by passes. |
| 10.1 | Pufendorf, De statu imperii Germanici 1667 | The base is not the first printing. "Genevae, ... | D |  | No Geneva 1667 copy on archive.org (searched). The other sites refuse this session. |
| 10.2 | Pufendorf, De statu imperii Germanici 1667 | VI.6 (p. 161): the print reads "liberalitate" under ... | C |  | Keep "liberalitate" as printed (VI.6), or emend to "libertate"? |
| 10.3 | Pufendorf, De statu imperii Germanici 1667 | I.1: the print has Germany bounded "ad Orientem ... | C |  | Keep the print's "ad Meridiem Rheno" (I.1), or follow the editio posthuma? |
| 10.4 | Pufendorf, De statu imperii Germanici 1667 | Seidler's English of the editio posthuma's changes (79 ... | C |  | Scope: the 1706 editio posthuma is on archive.org (bub_gb_AksQ4N0BfhYC, 265 leaves). Transcribe it (about $35) to give Seidler's English a Latin base? |
| 10.5 | Pufendorf, De statu imperii Germanici 1667 | Bohun's English is Liberty Fund's text. Seidler's brackets ... | B | J12 | Download the 1696 film (archive.org, 239 leaves). Claude Opus reads the 133 places; Claude Sonnet reads the page breaks, Claude Opus checks. |
| 10.6 | Pufendorf, De statu imperii Germanici 1667 | The alignment is by sentence length. Bohun renders ... | A | J12 | Script: fix the known shift at VI.7 (pairs 13-15). The rest is alignment by machine. |
| 10.7 | Pufendorf, De statu imperii Germanici 1667 | 345 translation flags from one reader (Claude Sonnet), ... | E-pending |  | Translation flags read once: the second reading is running. |
| 10.8 | Pufendorf, De statu imperii Germanici 1667 | No divergence screen was run. | A | J12 | Divergence screen against Grotius and the Elementorum: Claude Sonnet screens, Claude Opus verifies. |
| 10.9 | Pufendorf, De statu imperii Germanici 1667 | No reuse table. The texts Pufendorf names (Tacitus, ... | C |  | Scope: add Tacitus's Germania, Hippolithus a Lapide or Conring as source texts? |
| 11.1 | Turnbull, Observations upon Liberal Education 1742 | Quotation marks. Moore supplies the marks Turnbull left ... | B | J13 | Crops of the 223 unread marks (quotes.json gives leaf and box); 96 leaves on disk, 39 on archive.org. Claude Sonnet reads, Claude Opus checks. |
| 11.2 | Turnbull, Observations upon Liberal Education 1742 | One copy of 1742 was found online, the ... | D |  | Only the ECCO film is on archive.org (searched). |
| 11.3 | Turnbull, Observations upon Liberal Education 1742 | "found" (P1.98, "must not the instruments and utensils ... | C |  | Keep "found" as printed (P1.98), or emend to "sound"? |
| 11.4 | Turnbull, Observations upon Liberal Education 1742 | Quotations stay as Turnbull prints them, where they ... | C |  | Keep Turnbull's quotations as printed where they differ from their sources? |
| 11.5 | Turnbull, Observations upon Liberal Education 1742 | The reuse screen takes four passages of the ... | C |  | Scope: add Shaftesbury's Characteristicks (archive.org OCR) so the four passages can point to him? |
| 11.6 | Turnbull, Observations upon Liberal Education 1742 | The 15 rows of the Ancient Painting table ... | D |  | Unit ids are fixed by rule, and check_links.js reports a break. |
| 11.7 | Turnbull, Observations upon Liberal Education 1742 | The edition keeps two spaces at 444 of ... | A | J02 | Shared fix with the Collection entry: one space at each page break, offsets shifted. |
| 11.8 | Turnbull, Observations upon Liberal Education 1742 | The glosses were not checked by hand. The ... | A | J08 | Gloss check (75 glosses). The Greek has no accents in the print. |
| 11.9 | Turnbull, Observations upon Liberal Education 1742 | tools/link_editions.py was not run. | A | J01 | Shared fix: run tools/link_editions.py once it keeps the links set by passes. |
| 12.1 | Turnbull, Education for Life | Turnbull's graduation theses (Aberdeen 1723, 1726) are left ... | D |  | No scan of the Aberdeen theses on archive.org (searched). |
| 12.2 | Turnbull, Education for Life | The letters and "The Religion of the State" ... | D |  | No witness beyond the editors' text is open. |
| 12.3 | Turnbull, Education for Life | The six prints were checked against the OCR ... | D |  | Read twice already; the poor OCR is a limit of method. |
| 12.4 | Turnbull, Education for Life | The print's own misprints stay where the editors ... | C |  | Keep the print's misprints as printed (the collection's rule), or add an emendation layer? |
| 12.5 | Turnbull, Education for Life | The Miracles is the third edition (1739); 1731 ... | B | J31 | The OCR of 1731 and 1732 is on disk (work/turnbull_life/ia). A script collates; Claude Sonnet reads the differences on archive.org images, Claude Opus checks. |
| 12.6 | Turnbull, Education for Life | Only Turnbull's parts of the Three Dissertations, the ... | C |  | Scope: add the translations and the rest of the Treatise on Ancient Painting? |
| 12.7 | Turnbull, Education for Life | The Impartial Enquiry and the Principles both appeared ... | D |  | Which appeared first is not known from any source here. |
| 12.8 | Turnbull, Education for Life | The merge's source check dropped 35 gloss sources ... | A | J08 | Gloss check of the 35 restored sources. |
| 12.9 | Turnbull, Education for Life | The Principles (rank 25, already published) could take ... | A | J31 | Script: add the 12 suggested rows (principles_suggested.json) to turnbull-principles-1740 and raise its version. |
| 12.10 | Turnbull, Education for Life | tools/link_editions.py was not run. | A | J01 | Shared fix: run tools/link_editions.py once it keeps the links set by passes. |
| 13.1 | Millar, Historical View 1803 | The base is 1803 (Liberty Fund's copy text), ... | B | J22 | Download the OCR of the 1787 and 1790 prints (archive.org). A script collates Books I-II; Claude Sonnet reads the differences on page crops, Claude Opus checks. |
| 13.2 | Millar, Historical View 1803 | The text is Phillips and Smith's (OLL XML), ... | D |  | A slip both OCRs share is a limit of method. |
| 13.3 | Millar, Historical View 1803 | Restore or keep: wording and spellings Liberty Fund ... | C |  | Restore or keep: accept the line drawn between restored wording and kept corrections, or review it? |
| 13.4 | Millar, Historical View 1803 | 1803 differs from 1787 and 1790 in places ... | C |  | Editorial: emend 1803 from 1787 and 1790 where 1803 looks like a misprint? |
| 13.5 | Millar, Historical View 1803 | The Latin misprints of Millar's notes are kept ... | A | J08 | Gloss check (110 glosses). The Latin misprints stay by rule. |
| 13.6 | Millar, Historical View 1803 | Vol. I, pp. 96 and 97 are wanting ... | B | J22 | Read pp. 263 and 482 and the contents page breaks on their images (archive.org). |
| 13.7 | Millar, Historical View 1803 | The 17 rows of the Ranks table point ... | D |  | Unit ids are fixed by rule, and check_links.js reports a break. |
| 13.8 | Millar, Historical View 1803 | tools/link_editions.py was not run. | A | J01 | Shared fix: run tools/link_editions.py once it keeps the links set by passes. |
| 14.1 | Millar, Distinction of Ranks 1806 | The base is 1806 (Liberty Fund's copy text), ... | A | J07 | Script: write the 310 places of qc.json (r79) as a layer of the readings of 1779; Claude Opus checks a sample. |
| 14.2 | Millar, Distinction of Ranks 1806 | 1806's own misprints stay where Garrett keeps them ... | C |  | Keep the print's misprints as printed (the collection's rule), or add an emendation layer? |
| 14.3 | Millar, Distinction of Ranks 1806 | Punctuation was checked only where both 1806 OCRs ... | D |  | Punctuation where the OCRs disagree cannot be decided without a full image reading. Limit of method. |
| 14.4 | Millar, Distinction of Ranks 1806 | The note marks are set by rule, by ... | B | J07 | Crops of the 235 note anchors and marks on the 1806 pages (57 images on disk, the rest on archive.org). Claude Sonnet reads, Claude Opus checks. |
| 14.5 | Millar, Distinction of Ranks 1806 | Line-end hyphens at 1806 page breaks are dropped ... | D |  | A rule: the print cannot decide a word it divides at a line end. |
| 14.6 | Millar, Distinction of Ranks 1806 | The Greek (Herodotus, Aristotle, Homer) is printed with ... | C |  | Policy: keep the Greek as printed or correct its accents? |
| 14.7 | Millar, Distinction of Ranks 1806 | tools/link_editions.py was not run. | A | J01 | Shared fix: run tools/link_editions.py once it keeps the links set by passes. |
| 15.1 | Pufendorf, Einleitung 1682 | The licence: the TEI header of the DTA ... | C |  | Licence: ask the DTA which licence holds, or keep CC BY-SA 4.0 as the TEI header gives it? |
| 15.2 | Pufendorf, Einleitung 1682 | The 1684 edition ("zum andern mal gedruckt und ... | B | J28 | The 1684 OCR is on disk (work/pufendorf_einleitung/ocr/11246842bsb). A script finds passages in one print and not the other; Claude Opus reads the candidates on 1684 images from archive.org. |
| 15.3 | Pufendorf, Einleitung 1682 | Three §§ are numbered wrong in the print: ... | D |  | Print facts, recorded and handled. |
| 15.4 | Pufendorf, Einleitung 1682 | The side notes come from the DTA. The ... | A | J28 | Script screen for split words in the side notes against the DTA vocabulary; Claude Sonnet reads the candidates on the scans on disk. |
| 15.5 | Pufendorf, Einleitung 1682 | The English layer leaves out Crull's dedication and ... | A | J36 | No flags yet: a first reading of the English against the German by Claude Sonnet (about 30 readers). The omitted dedication and chapter XIII have no German. |
| 15.6 | Pufendorf, Einleitung 1682 | The Errata are not applied. The Register keeps ... | C |  | Policy: apply the Errata or not? The Register spacing is a script fix either way. |
| 15.7 | Pufendorf, Einleitung 1682 | tools/link_editions.py was not run. | A | J01 | Shared fix: run tools/link_editions.py once it keeps the links set by passes. |
| 16.1 | Collection (2026-12-23) | Four editions built from the OLL XML keep ... | A | J02 | Script: one space before each break in the four editions and Turnbull's Observations; shift offsets in text, layers and reuse rows; check_edition and check_links. |
| 16.2 | Collection (2026-12-23) | work/latlib/segments.json: the Latin Library's segments of Cicero's De ... | A | J02 | Script: give each De legibus segment Cicero's section from its text, and correct the loci of every reuse row that cites it. |
| 17.1 | De Lolme, Constitution of England 1784 | The base is London 1784, De Lolme's own ... | C |  | Scope: the French of 1771 (archive.org constitutiondel02lolmgoog). Transcribe it as a text of the collection (about $30)? |
| 17.2 | De Lolme, Constitution of England 1784 | The text is Lieberman's (OLL XML), checked against ... | D |  | A slip the three OCRs share is a limit of method. |
| 17.3 | De Lolme, Constitution of England 1784 | 1784's misprints that Lieberman keeps stay where the ... | C |  | Keep the print's misprints as printed (the collection's rule), or add an emendation layer? |
| 17.4 | De Lolme, Constitution of England 1784 | "sailed" for the XML's "failed" (B2.20.19, note) rests ... | A | J30 | Claude Opus reads the letter in the other two 1784 copies on the images on disk. |
| 17.5 | De Lolme, Constitution of England 1784 | Where a note mark of the print stands ... | C |  | Editorial: keep both stops where a note mark stood between them, or keep one? |
| 17.6 | De Lolme, Constitution of England 1784 | The French in the notes (the Rolls of ... | A | J30 | Claude Sonnet glosses the French De Lolme does not translate; the 26 labels by script. |
| 17.7 | De Lolme, Constitution of England 1784 | Montesquieu, Blackstone, Rousseau, Hume and Livy, whom De ... | C |  | Scope: add Montesquieu, Blackstone, Rousseau, Hume or Livy as source texts? |
| 17.8 | De Lolme, Constitution of England 1784 | work/latlib/segments.json: the 351 De legibus segments of The ... | A | J02 | The same fix as the Collection entry. |
| 17.9 | De Lolme, Constitution of England 1784 | tools/link_editions.py was not run. | A | J01 | Shared fix: run tools/link_editions.py once it keeps the links set by passes. |
| 18.1 | Marcus Aurelius, Meditations 1742 | The text is Moore and Silverthorne's (OLL XML), ... | B | J23 | Crops of the 354 unread places (119 film images on disk, the rest on archive.org). Claude Sonnet reads, Claude Opus checks. |
| 18.2 | Marcus Aurelius, Meditations 1742 | The note marks are the editors' (, †, ... | A | J23 | Script: set the 1742 marks by the page breaks on disk (marks restart each page); Claude Opus checks sample pages. |
| 18.3 | Marcus Aurelius, Meditations 1742 | Errata 1-3 are taken in, as the editors ... | D |  | Decided: the errata leaf is the evidence. |
| 18.4 | Marcus Aurelius, Meditations 1742 | Restore or keep: 20 spellings the editors modernized ... | C |  | Restore or keep: accept the line drawn between restored wording and kept corrections, or review it? |
| 18.5 | Marcus Aurelius, Meditations 1742 | P. 249 has no OCR: its leaf is ... | B | J23 | Read p. 249 on its film image (archive.org) and place its break. |
| 18.6 | Marcus Aurelius, Meditations 1742 | The printer's advertisement (last leaf) is not in ... | A | J23 | A second reading of the advertisement by Claude Opus on its image. |
| 18.7 | Marcus Aurelius, Meditations 1742 | Four gloss source labels were dropped by the ... | A | J08 | The 4 source labels by script. |
| 18.8 | Marcus Aurelius, Meditations 1742 | tools/link_editions.py was not run. | A | J01 | Shared fix: run tools/link_editions.py once it keeps the links set by passes. |
| 19.1 | Kames, Essays 1779 | The base is 1779 (Liberty Fund's copy text), ... | A | J03 | Script: collate the keyed TCP text of 1751 (on disk) with 1779 as a layer; 1758 from its archive.org OCR. |
| 19.2 | Kames, Essays 1779 | No copy of 1779 was found (archive.org has ... | D |  | No copy of 1779 on archive.org (searched). |
| 19.3 | Kames, Essays 1779 | No 1779 page breaks: the XML has none. | D |  | The XML has none and no 1779 copy is reachable. |
| 19.4 | Kames, Essays 1779 | 90 slips of the XML corrected on the ... | C |  | Policy: keep the word divisions that stand in 1751 and 1758? |
| 19.5 | Kames, Essays 1779 | Moran's appendix records the significant variants only. Many ... | A | J03 | The same collation gives the smaller changes of 1751; 1758 by its OCR. |
| 19.6 | Kames, Essays 1779 | Kames argues with Hume, Clarke, Wollaston, Butler, Locke ... | C |  | Scope: add Hume's Treatise and Enquiry (ECCO-TCP) and the others as source texts? |
| 19.7 | Kames, Essays 1779 | tools/link_editions.py was not run (see the entry below). | A | J01 | Shared fix: run tools/link_editions.py once it keeps the links set by passes. |
| 20.1 | Fordyce, Elements 1754 | The text is Kennedy's (OLL XML), checked against ... | D |  | A slip both OCRs miss is a limit of method. |
| 20.2 | Fordyce, Elements 1754 | B1.4.3: Kennedy prints "repelled by such as are ... | C |  | Editorial: B1.4.3 restored as printed, defective. Keep? |
| 20.3 | Fordyce, Elements 1754 | The page breaks are placed by OCR alignment, ... | B | J32 | Crops of the first lines of every page (36 images on disk, the rest on archive.org). Claude Sonnet reads, Claude Opus checks. |
| 20.4 | Fordyce, Elements 1754 | The Account and the Advices rest on Kennedy's ... | D |  | The manuscript is not reachable. |
| 20.5 | Fordyce, Elements 1754 | The Greek of B1.4.8 ("Κ ιν νοημο κυνη") ... | D |  | Kept as printed; the gloss gives the reading. |
| 20.6 | Fordyce, Elements 1754 | No reuse table: the writers Fordyce names (Butler, ... | C |  | Scope: add Butler, Clarke or Wollaston as source texts? |
| 20.7 | Fordyce, Elements 1754 | tools/link_editions.py was not run (see the entry below). | A | J01 | Shared fix: run tools/link_editions.py once it keeps the links set by passes. |
| 21.1 | Turnbull, Principles 1740 | The text is Broadie's (OLL XML), not a ... | D |  | A slip one OCR shares is a limit of method. |
| 21.2 | Turnbull, Principles 1740 | Restore or keep: a change of wording or ... | C |  | Restore or keep: accept the line drawn between restored wording and kept corrections, or review it? |
| 21.3 | Turnbull, Principles 1740 | No errata leaf of vol. 2 was found ... | D |  | Neither film has the leaf; no other copy found. |
| 21.4 | Turnbull, Principles 1740 | The contents headings read "Chapter" where 1740 prints ... | A | J33 | Script: set the print's "CHAP." in the contents headings. |
| 21.5 | Turnbull, Principles 1740 | Long paragraphs are not split: C4.6.3 has 26,689 ... | C |  | Editorial: split long paragraphs such as C4.6.3 into units? |
| 21.6 | Turnbull, Principles 1740 | No divergence screen against Hutcheson was run. | A | J33 | Divergence screen against the Inquiry, the Passions and the System: Claude Sonnet screens, Claude Opus verifies. |
| 21.7 | Turnbull, Principles 1740 | tools/link_editions.py was not run (see the entry below). | A | J01 | Shared fix: run tools/link_editions.py once it keeps the links set by passes. |
| 22.1 | Bayle, Commentaire philosophique | The Toronto tome I repeats pp. 26-27 and ... | D |  | Both reachable copies are used. |
| 22.2 | Bayle, Commentaire philosophique | Letters lost in the gutter (Suplément pp. 74 ... | B | J18 | The EEBO copy holds tome II: read p. 255 there. No second 1688 Suplément found; its gutter letters stay from 1713. |
| 22.3 | Bayle, Commentaire philosophique | The second reader's accent changes were put to ... | A | J18 | Crops of the 85 places from the scans on disk; Claude Opus reads the accents. |
| 22.4 | Bayle, Commentaire philosophique | The reading text makes the print's spacing before ... | D |  | By design: the transcription keeps the print's spacing. |
| 22.5 | Bayle, Commentaire philosophique | Part III's extract XXIV is printed XXVI (scan ... | D |  | Print facts, recorded. |
| 22.6 | Bayle, Commentaire philosophique | The errata of the Suplément read "alice" for ... | D |  | Decided on the errata and the text. |
| 22.7 | Bayle, Commentaire philosophique | The Greek of BAY86A scan 50 and BAY86B ... | B | J18 | Claude Opus reads the Greek of the two pages in the EEBO copy beside the crops on disk. |
| 22.8 | Bayle, Commentaire philosophique | The English layer leaves out the notes of ... | C |  | Scope: add the 1708 translator's notes, or the front matter, to the English layer? |
| 22.9 | Bayle, Commentaire philosophique | Bayle's sources (Augustine's letters, the Fathers, Maimbourg, the ... | C |  | Scope: add Augustine's letters or Locke's Epistola as source texts? |
| 22.10 | Bayle, Commentaire philosophique | tools/link_editions.py was not run (see the entry below). ... | A | J01 | Shared fix: run tools/link_editions.py once it keeps the links set by passes. |
| 23.1 | Bellarmine, De laicis and Tractatus | De officio primario summi pontificis (the memorandum to ... | D |  | No scan of Le Bachelet 1913 on archive.org (searched). |
| 23.2 | Bellarmine, De laicis and Tractatus | De laicis rests on Paris 1620. It lacks ... | D |  | The APUG manuscripts are not reachable. |
| 23.3 | Bellarmine, De laicis and Tractatus | Letters lost at the cut edge of the ... | B | J25 | Three other 1620 copies are on archive.org. Find the one with De laicis; Claude Opus reads the supplied letters and the 34 doubts there. |
| 23.4 | Bellarmine, De laicis and Tractatus | The archive.org OCR of the Paris copy is ... | D |  | The two readings are the check. Limit of method. |
| 23.5 | Bellarmine, De laicis and Tractatus | The Hebrew of coll. 507-508 is set left ... | C |  | Editorial: keep the Hebrew reversed, or keep the print's order? |
| 23.6 | Bellarmine, De laicis and Tractatus | English alignment: the unit boundaries were moved by ... | A | J25 | Script and hand: fix the four known misalignments. The Vivès text is not compared. |
| 23.7 | Bellarmine, De laicis and Tractatus | Reuse: 11 rows of the Tractatus against De ... | A | J25 | Script and Claude Sonnet: set the incoming Scripture rows of Suárez and Grotius to possible. |
| 23.8 | Bellarmine, De laicis and Tractatus | Scripture, the Fathers, the councils, canon law and ... | C |  | Scope: add Barclay's De potestate papae 1609 (archive.org, Google scan and EEBO film) as a source? About $3 on its OCR. |
| 23.9 | Bellarmine, De laicis and Tractatus | tools/link_editions.py was not run (see the entry below). ... | A | J01 | Shared fix: run tools/link_editions.py once it keeps the links set by passes. |
| 24.1 | Grotius, De veritate 1724 | The Naples copy lacks pp. 242 and 260. ... | D |  | No second 1724 copy on archive.org (searched). |
| 24.2 | Grotius, De veritate 1724 | The English layer is the London printing of ... | C |  | Scope: Clarke's English is not in the OLL S3 list; an ECCO film of an English translation of 1711, probably Clarke's first edition, is on archive.org. Keep the 1829 text, or build Clarke from the film? |
| 24.3 | Grotius, De veritate 1724 | The dedication "Veritatis et virtutis amantibus", the Analysis, ... | D |  | Those parts have no counterpart in the other language. |
| 24.4 | Grotius, De veritate 1724 | 53 marks of doubt remain, most in the ... | A | J19 | Crops from the scans on disk (VER24, VER24H). Claude Opus reads the 53 places and the remarks in work/tr/VER24_check/. |
| 24.5 | Grotius, De veritate 1724 | Grotius's own edition (Paris 1640) is not transcribed. ... | C |  | Scope: collate a lifetime print of Grotius (Oxford 1639 or 1650, EEBO films on archive.org)? No Paris 1640 found. |
| 24.6 | Grotius, De veritate 1724 | tools/link_editions.py was not run (see the entry below). ... | A | J01 | Shared fix: run tools/link_editions.py once it keeps the links set by passes. |
| 25.1 | Thomasius, six essays | The Mittel-Dingen rests on the German of 1705. ... | D |  | No copy of the 1695 Latin disputation on archive.org (searched). |
| 25.2 | Thomasius, six essays | The German versions of An haeresis (1705) and ... | C |  | Scope: the German De crimine magiae (Kurtze Lehr-Sätze, 1703/1704) is on archive.org (10133195bsb, 107 leaves). Transcribe it (about $15)? No German An haeresis found. |
| 25.3 | Thomasius, six essays | An haeresis keeps the praeses's letter (4 pages). ... | D |  | By design: the edition keeps the whole print. |
| 25.4 | Thomasius, six essays | De crimine magiae: the English side notes come ... | A | J27 | Script: split the Summaria into its items and align the English side notes. |
| 25.5 | Thomasius, six essays | The copy of the 1707 preface has a ... | D |  | By design: marginalia are not part of the print. |
| 25.6 | Thomasius, six essays | The Mittel-Dingen section title has no imprint. "Halle, ... | D |  | A check needs a bibliography this session cannot reach. |
| 25.7 | Thomasius, six essays | In the Fraktur volumes the transcribers write "J" ... | A | J27 | Script lists the words in "I" in the Fraktur volumes; Claude Opus reads them on crops of the scans on disk. |
| 25.8 | Thomasius, six essays | Print errors followed by sequence: Mittel-Dingen Zugabe "9." ... | D |  | Print facts, recorded. |
| 25.9 | Thomasius, six essays | The OCR check is weak for the Fraktur ... | D |  | The two readings are the check. Limit of method. |
| 25.10 | Thomasius, six essays | Incoming links: the later texts of the collection ... | A | J27 | Script screen of the later texts of the collection against the six essays; Claude Sonnet reads the candidates. |
| 25.11 | Thomasius, six essays | tools/link_editions.py was not run (see the entry below). | A | J01 | Shared fix: run tools/link_editions.py once it keeps the links set by passes. |
| 26.1 | Hutcheson, Logic, Synopsis, De socialitate | The Logic rests on the reprint of 1778 ... | D |  | No 1756 Logic or 1730 oration on archive.org (searched). |
| 26.2 | Hutcheson, Logic, Synopsis, De socialitate | The oration's title page is wanting in the ... | D |  | archive.org has one copy of 1756. |
| 26.3 | Hutcheson, Logic, Synopsis, De socialitate | The Logic's Part I has no chapter IV ... | D |  | Needs the 1756 Logic, which is not reachable. |
| 26.4 | Hutcheson, Logic, Synopsis, De socialitate | The Synopsis units are cut at the side ... | A | J26 | Claude Opus reads the 8 places on the MET44 scans on disk; a script moves the cuts. |
| 26.5 | Hutcheson, Logic, Synopsis, De socialitate | The errata of the Synopsis (scan 8) are ... | C |  | Policy: apply the errata of the Synopsis or not? |
| 26.6 | Hutcheson, Logic, Synopsis, De socialitate | 15 marks of doubt remain in the Synopsis, ... | B | J26 | Download the 15 pages from the 1749 copy (synopsismetaphys00hutc_0); Claude Opus reads them. The 3 Logic places stay: no second 1778 copy. |
| 26.7 | Hutcheson, Logic, Synopsis, De socialitate | On ten dark pages of the Logic film ... | D |  | The two readings are the check. Limit of method. |
| 26.8 | Hutcheson, Logic, Synopsis, De socialitate | tools/link_editions.py was not run. Run now, it would ... | A | J01 | The consequences listed here are the input of J01. |
| 27.1 | Hutcheson, System 1755 | The base is the Liberty Fund text from ... | C |  | Scope: transcribe the System from the 1755 scan (about 800 pages, about $100) for a print base with italics? |
| 27.2 | Hutcheson, System 1755 | The manuscript readings are the editors'. They were ... | D |  | The manuscript is not reachable. |
| 27.3 | Hutcheson, System 1755 | The dedication stands on unnumbered pages. The viewer ... | A | J14 | Script: page labels for the unnumbered dedication pages in edition.json. |
| 27.4 | Hutcheson, System 1755 | The Inquiry and the Essay are read from ... | A | J14 | The rows now point to the Inquiry and Passions editions. A script marks rows whose words change in their 1729, 1738 and 1742 variants layers. |
| 27.5 | Hutcheson, System 1755 | The parallels with the Institutio rest on one ... | A | J14 | Claude Sonnet reads the 40 missing pairs; Claude Opus verifies. |
| 27.6 | Hutcheson, System 1755 | English against Latin was not run for Grotius, ... | A | J14 | Script finds the 37 mentions without rows and their cited §§; Claude Sonnet writes citation rows. |
| 27.7 | Hutcheson, System 1755 | The glosses were not checked by hand. | A | J08 | Gloss check (96 glosses). |
| 28.1 | Thomasius, Institutiones 1688 | "Deus" set in small capitals inside italic passages ... | C |  | Editorial: write "Deus" in small capitals as DEUM or as Deum throughout? |
| 28.2 | Thomasius, Institutiones 1688 | Four marks of doubt are left in the ... | B | J20 | Read the four places in the Halle 1702 printing (archive.org 11224615bsb); Claude Opus. |
| 28.3 | Thomasius, Institutiones 1688 | The German pages of the Dissertatio (scans 77-94) ... | D |  | The second reading is the only check. Limit of method. |
| 28.4 | Thomasius, Institutiones 1688 | Two § numbers are misprinted and kept as ... | D |  | Print facts, recorded. |
| 28.5 | Thomasius, Institutiones 1688 | The later editions (Halle 1694 to 1730) were ... | C |  | Scope: collate the editions of 1694 to 1730 (scans listed in the plan)? |
| 28.6 | Thomasius, Institutiones 1688 | Ahnert follows a later edition at I.1.75 (his ... | B | J20 | Script: check the flagged places against the OCR of a later edition (1702); Claude Opus reads the cases. |
| 28.7 | Thomasius, Institutiones 1688 | The reuse tables cover 7 of Thomasius's 59 ... | A | J20 | Script finds the mentions and cited places; Claude Sonnet writes citation rows (Pufendorf now against the Latin DJNG). |
| 28.8 | Thomasius, Institutiones 1688 | The Digest, which Thomasius cites, was not compared. ... | D |  | Only Book I of the Digest is reachable as text. |
| 29.1 | Hutcheson, Institutio 1745 | The base is Turco's text from the OLL ... | D |  | No 1745 copy on archive.org (searched). |
| 29.2 | Hutcheson, Institutio 1745 | The 1742 readings are Turco's. They were not ... | B | J21 | Download the OCR of the Boston 1742 copy (philosophiaemora00hutc). A script checks Turco's 1742 readings; Claude Opus reads doubtful places on its images. |
| 29.3 | Hutcheson, Institutio 1745 | Six readings inside Turco's 1742 text look like ... | B | J21 | Read the ten words on the 1742 images; Claude Opus. |
| 29.4 | Hutcheson, Institutio 1745 | Greek: g31 "ὑψικάρδιον" has an uncertain first letter. ... | B | J21 | Read g31, g47 (1787 scan 244) and g50, g52, g54 in 1742; Claude Opus. |
| 29.5 | Hutcheson, Institutio 1745 | The English notes may keep short comments of ... | A | J21 | Script lists bracketed comments under 60 characters; Claude Sonnet sorts Hutcheson's from Turco's. |
| 29.6 | Hutcheson, Institutio 1745 | Hutcheson's English works in the collection (Inquiry 1726, ... | A | J21 | A parallel screen of the Institutio against the Inquiry and the Passions by Claude Sonnet, as for the System; Claude Opus verifies. |
| 29.7 | Hutcheson, Institutio 1745 | Reuse finds shared wording only. Hutcheson paraphrases Carmichael ... | D |  | Paraphrase is beyond shared-wording reuse. Limit of method. |
| 29.8 | Hutcheson, Institutio 1745 | Translation flags may mark places where the 1747 ... | B | J21 | Script: mark the flags whose Latin reads otherwise in 1742. |
| 30.1 | Carmichael, Supplementa 1724 | The 1724 print heads the observation on I.7 ... | C |  | Editorial: move the observation to I.7.3 as Silverthorne numbers it, against the print's "§ II."? |
| 30.2 | Carmichael, Supplementa 1724 | Silverthorne's numbers that do not match the Latin, ... | D |  | A recorded concordance; nothing open. |
| 30.3 | Carmichael, Supplementa 1724 | The observation on advocates and physicians (II.18.10, mark ... | D |  | A fact of the 2002 edition. |
| 30.4 | Carmichael, Supplementa 1724 | The editors give Carmichael's cross-references as their own ... | C |  | Editorial: convert the editors' cross-references to Carmichael's chapters, or keep them as printed? |
| 30.5 | Carmichael, Supplementa 1724 | 317 of the 517 observations have no English: ... | D |  | The 2002 edition leaves them out. |
| 31.1 | Pufendorf, Elementorum 1672 | Who wrote the appendix on the moral sphere ... | D |  | Not settled by any source here. |
| 31.2 | Pufendorf, Elementorum 1672 | The preface is cut by page (Praef.1-6): the ... | A | J34 | Claude Opus marks the paragraphs on the six preface pages (ELE72 scans on disk); new ids with aliases. |
| 31.3 | Pufendorf, Elementorum 1672 | The English layer is Behme's revision of Oldfather ... | C |  | Scope: a Carnegie scan is on archive.org (in.ernet.dli.2015.89799, volume not checked). Use Oldfather 1931 beside Behme? |
| 31.4 | Pufendorf, Elementorum 1672 | Hobbes is not in the collection. Pufendorf names ... | C |  | Scope: add Hobbes (EEBO-TCP has Leviathan and De corpore politico in English) as a source text? |
| 31.5 | Pufendorf, Elementorum 1672 | The first edition (The Hague 1660, MDZ bsb10565726) ... | C |  | Scope: collate the Jena 1669 reprint "ad exemplar Hagiense" (archive.org) for the text of 1660? |
| 31.6 | Pufendorf, Elementorum 1672 | Divergences: the screen paired 40 §§ with Grotius ... | A | J34 | Extend the divergence screen to all §§: Claude Sonnet screens, Claude Opus verifies. |
| 32.1 | Cumberland, De legibus naturae 1672 | Hobbes is not in the collection. Cumberland argues ... | C |  | Scope: add Hobbes as a source text? |
| 32.2 | Cumberland, De legibus naturae 1672 | The Berkeley copy lacks the Prolegomena; they come ... | C |  | Scope: collate Lübeck 1683 or Dublin 1720 (both on archive.org)? |
| 32.3 | Cumberland, De legibus naturae 1672 | 6 marks of doubt in the Latin on ... | A | J17 | Crops of the 41 places from the scans on disk (CUM72, CUM72M, MAX27); Claude Opus. |
| 32.4 | Cumberland, De legibus naturae 1672 | Maxwell's scans 331-332 (pp. 127-128) stopped the Sonnet ... | A | J17 | Claude Opus reads the two pages on the MAX27 images on disk. |
| 32.5 | Cumberland, De legibus naturae 1672 | The English is aligned by sentence length. The ... | A | J17 | Realign II.24, V.51, V.56, V.58 and VI.6-7 by hand; Claude Sonnet flags those units again. |
| 32.6 | Cumberland, De legibus naturae 1672 | Maxwell numbers §§ differently in II, VIII and ... | D |  | Maxwell's numbering differs; alignment by blocks is a limit of method. |
| 32.7 | Cumberland, De legibus naturae 1672 | Reuse: 14 of the 20 mentions of Grotius, ... | A | J17 | Script finds the 14 mentions; Claude Sonnet writes citation rows. |
| 32.8 | Cumberland, De legibus naturae 1672 | Divergences: the screen paired 60 §§ with Grotius ... | A | J17 | Extend the divergence screen to all §§: Claude Sonnet screens, Claude Opus verifies. |
| 32.9 | Cumberland, De legibus naturae 1672 | Incoming links: 8 of the 19 Burlamaqui rows ... | A | J17 | Script: search the 3 phrases in CUM44 and the Latin; place the rows that match. |
| 32.10 | Cumberland, De legibus naturae 1672 | 3 glosses doubt the Greek. VII.9 "χῆμα" is ... | A | J17 | Claude Opus reads II.24 and V.13 on crops. |
| 32.11 | Cumberland, De legibus naturae 1672 | Lists regenerated by python3 tools/transcription/jbp_open.py cumberland-de-legibus-1672. | D |  | A note on how the lists are made; nothing open. |
| 33.1 | Heineccius, Elementa 1738 | 6 marks of doubt on 5 pages are ... | B | J16 | Read the six places in the Naples copy (archive.org bub_gb_QeiUgZDCT_4C); Claude Opus. |
| 33.2 | Heineccius, Elementa 1738 | 16 glosses say the Greek is corrupt. Some ... | A | J16 | Crops of the 16 places from the scans on disk; Claude Opus. |
| 33.3 | Heineccius, Elementa 1738 | The print's § numerals run off in both ... | A | J16 | Script: a concordance of printed numerals to unit ids, used to link the cross-references. |
| 33.4 | Heineccius, Elementa 1738 | The preface stands as one unit of 16 ... | D |  | The print has no indents. |
| 33.5 | Heineccius, Elementa 1738 | Reuse: 48 of the 54 mentions of Pufendorf ... | A | J16 | Latin pass against pufendorf-de-jure-naturae-1688 by script; Claude Sonnet reads the candidates. Grotius mentions as citation rows. |
| 33.6 | Heineccius, Elementa 1738 | Divergences against Barbeyrac's French of Pufendorf compare Heineccius's ... | A | J16 | Divergences against the Latin of 1688: Claude Sonnet screens, Claude Opus verifies. |
| 33.7 | Heineccius, Elementa 1738 | Cost: three of the four Claude Opus divergence ... | D |  | A cost record; the turns are gone. |
| 33.8 | Heineccius, Elementa 1738 | Lists regenerated by python3 tools/transcription/jbp_open.py heineccius-elementa-1738. | D |  | A note on how the lists are made; nothing open. |
| 34.1 | Grotius, De iure belli ac pacis 1646 | 149 glosses say the Greek is corrupt or ... | A | J15 | Crops of the 149 places from the scans on disk (JBP46, JBP46h); Claude Opus. |
| 34.2 | Grotius, De iure belli ac pacis 1646 | 324 marks of doubt on 192 pages are ... | A | J15 | Crops of the 324 marks; Claude Sonnet first, Claude Opus checks. |
| 34.3 | Grotius, De iure belli ac pacis 1646 | Two flags mark a negative the English lacks: ... | B | J15 | Read the two places in the 1738 print (archive.org rightsofwarpeace00grot). |
| 34.4 | Grotius, De iure belli ac pacis 1646 | Reuse: 60 of the 205 citations of Cicero ... | A | J15 | Script finds the 154 citations without rows; Claude Sonnet writes citation rows. |
| 34.5 | Grotius, De iure belli ac pacis 1646 | Lists regenerated by python3 tools/transcription/jbp_open.py. | D |  | A note on how the lists are made; nothing open. |
| 35.1 | Pufendorf, De officio 1673 | The Elenchus keeps three marks of doubt. It ... | D |  | The Elenchus is not in the edition. |
| 35.2 | Pufendorf, De officio 1673 | (2026-12-11, version 1.2) The 775 rows against De ... | A | J05 | The links to the Latin are being made now. The 1684 additions layer (J05) then marks the rows on passages later than 1673. |
| 36.1 | Collection | (Closed 2026-12-14, wolff-jus-gentium-1749 1.4.) The two Wolff tables ... | E |  | Closed 2026-12-14 (wolff-jus-gentium-1749 1.4). |

## Jobs

Ordered by value for the edition's reader per dollar. Each job is for one builder agent, for one edition or one shared fix. The reading passes run in the main session on batch files the builder prepares (lean-reader agents with Read and Write only). Downloads go to a new folder under `work/open_problems/dl/`; no file planned is over 5 MB. Python that reads downloaded files runs with `python3 -I`.

| Job | Title | Items | Cost |
|---|---|---|---|
| J01 | Shared: run tools/link_editions.py | 21 | $1.0 |
| J02 | Shared: page-break spaces and the Latin Library loci | 4 | $0.0 |
| J03 | Kames: readings of the first editions from the keyed TCP texts | 7 | $4.0 |
| J04 | Jus feciale: the 1703 page breaks and the OCR differences | 2 | $8.0 |
| J05 | DJNG: the 1684 additions, the doubts, the ligatures, Kennett's notes, the remap | 7 | $4.5 |
| J06 | Hutcheson, Fable and Burnet letters: Mandeville 1725 and the Inquiry of 1725 | 2 | $2.5 |
| J07 | Millar, Ranks: the 1779 layer and the note marks | 2 | $2.0 |
| J08 | Shared: gloss checks and dropped source labels | 11 | $4.5 |
| J09 | Mackintosh: the French of the Vindiciae, the Discourse of 1800, the Letter, the State of France, the sources | 5 | $5.0 |
| J10 | Kames, Sketches: Harris's variants, the two 1788 copies, f and long s | 5 | $3.5 |
| J11 | Kames, Equity: the 480 OCR places, Lobban's references, four pages | 3 | $3.0 |
| J12 | Pufendorf, De statu: Bohun's 1696 print, VI.7, divergences | 3 | $4.0 |
| J13 | Turnbull, Observations: the quotation marks | 1 | $1.5 |
| J14 | Hutcheson, System: pairs, mentions, variants, dedication | 4 | $2.0 |
| J15 | Grotius, DJBP: Greek, doubts, 1738, citations | 4 | $6.0 |
| J16 | Heineccius: doubts, Greek, numerals, Pufendorf in Latin | 5 | $5.0 |
| J17 | Cumberland: doubts, Maxwell, alignment, mentions, divergences | 7 | $5.0 |
| J18 | Bayle: accents, Greek, tome II p. 255 | 3 | $1.0 |
| J19 | Grotius, De veritate: the marks of doubt | 1 | $1.0 |
| J20 | Thomasius, Institutiones: doubts, Ahnert, citations | 3 | $2.0 |
| J21 | Hutcheson, Institutio: the 1742 copy, Greek, parallels | 6 | $3.5 |
| J22 | Millar, Historical View: 1787 and 1790 | 2 | $3.5 |
| J23 | Aurelius: the single-film places, p. 249, note marks, advertisement | 4 | $2.0 |
| J24 | Suárez: word breaks | 1 | $1.0 |
| J25 | Bellarmine: a second Paris copy, alignment, Scripture rows | 3 | $2.0 |
| J26 | Hutcheson, Synopsis: cuts and doubts | 2 | $1.0 |
| J27 | Thomasius, essays: I and J, the Summaria, incoming links | 3 | $1.5 |
| J28 | Einleitung: the 1684 print, side-note spaces | 2 | $1.5 |
| J29 | Kames, Criticism and Law-Tracts: page readings, contents, index | 4 | $0.7 |
| J30 | De Lolme: "sailed", French glosses | 2 | $0.5 |
| J31 | Turnbull, Education for Life: the Principles rows, Miracles 1731 and 1732 | 2 | $1.0 |
| J32 | Fordyce: page breaks | 1 | $1.7 |
| J33 | Turnbull, Principles: contents, divergences from Hutcheson | 2 | $2.5 |
| J34 | Elementorum: preface paragraphs, divergences | 2 | $3.0 |
| J35 | Viewer: § 0 units and the Burnet table's link label | 2 | $0.0 |
| J36 | Einleitung: first reading of translation flags | 1 | $20.0 |
| All | | 139 | $110.9 |

### J01. Shared: run tools/link_editions.py ($1.0)

Items: 2.9 (A), 5.10 (A), 6.9 (A), 7.11 (A), 8.10 (A), 9.9 (A), 11.9 (A), 12.10 (A), 13.8 (A), 14.7 (A), 15.7 (A), 17.9 (A), 18.8 (A), 19.7 (A), 20.7 (A), 21.7 (A), 22.10 (A), 23.9 (A), 24.6 (A), 25.11 (A), 26.8 (A).

Value: Links from 21 editions' tables to the editions they cite; one run serves the whole collection.

1. Change link_editions.py so that it keeps a `toUnit` that a pass set and only reports where its own match differs.
2. Run it on all tables. List the 27 links it would drop and the 19 it would change (the Hutcheson Logic entry names them).
3. Claude Opus reads the 46 disagreements against both units (one small agent).
4. check_links.js OK; raise the MINOR version of each edition whose tables change; one changelog line each.

### J02. Shared: page-break spaces and the Latin Library loci ($0.0)

Items: 11.7 (A), 16.1 (A), 16.2 (A), 17.8 (A).

Value: Wrong loci in Cicero rows are visible to readers; the spaces break the format rule. Script only.

1. Five editions (Inquiry 207, Passions 279, Turnbull Principles 868, Fordyce 292, Turnbull Observations 444 breaks): drop the space after each marker and shift every later offset in text, layers and incoming and outgoing reuse rows.
2. work/latlib/segments.json: set each De legibus segment's locus from the "[31]" in its text. Find every reuse table that cites De legibus from these segments (grep the loci "§ n") and correct the loci.
3. check_edition.js for the five editions, check_links.js; changelogs.

### J03. Kames: readings of the first editions from the keyed TCP texts ($4.0)

Items: 7.1 (A), 8.1 (A), 8.6 (A), 9.1 (A), 9.5 (A), 19.1 (A), 19.5 (A).

Value: Kames's own revisions, recorded for four books, from keyed texts already on disk.

1. Texts on disk: Criticism 1762 (work/kames_criticism/tcp/K035616.001-.003), Law-Tracts 1758 (work/kames_tracts/tcp/K057665.001-.002), Essays 1751 (work/kames/tcp/K059833.000), Sketches 1774 Dublin (work/kames_sketches/tcp/K059867.001-.004).
2. A script aligns each TCP text with the edition unit by unit (long s folded) and writes a variants layer: added, dropped and changed words, with the TCP page.
3. Criticism: add Jones's 17 notes on 1762 from the OLL XML. Criticism and Law-Tracts: take the forms of the divided compounds and the five hyphens from the TCP where Kames did not revise.
4. Law-Tracts 1761 and Essays 1758: download their OCR (archive.org historicallawtra00kame; the 1758 Essays film); a script keeps the places where the OCR reads real words that differ from both neighbours; Claude Sonnet reads them on page crops, Claude Opus checks.
5. Claude Opus checks a sample of 50 items a book against the TCP and the film (four small agents).

### J04. Jus feciale: the 1703 page breaks and the OCR differences ($8.0)

Items: 4.1 (A), 4.2 (A).

Value: Sure page citations of the 1703 English and a checked English text. Named by the user.

1. Material on disk: 389 film images (work/jus_feciale_en/ia/img), Tesseract readings and boxes (ia/ocr, film_djvu.xml), the break list (qc/leaves.tsv) and the candidates (qc/cands.tsv, 1,485 lines).
2. Breaks: for each of the 283 unread breaks and leaf 221, a crop of the last two lines of the page before and the first four of the page, with the XML words round the placed break. 7 batches of 40; Claude Sonnet (2 readers); Claude Opus reads the disagreements and the cases one word off (one small agent).
3. Differences: for each of the about 1,200 single-reading differences, a line crop and the XML line. 27 batches of 45; Claude Sonnet (6 readers); Claude Opus checks every proposed slip (one agent).
4. Apply the breaks and the FIX list in jfd_english.py and jfd_qc.py; rebuild english_dorrington.json; version 1.2.

### J05. DJNG: the 1684 additions, the doubts, the ligatures, Kennett's notes, the remap ($4.5)

Items: 1.1 (A), 1.3 (A), 1.4 (B), 1.5 (B), 1.6 (A), 1.10 (A), 35.2 (A).

Value: The additions of 1684 are a quarter of the book; the doubts touch the text itself.

1. Additions: a script aligns the 1688 text with the Lund 1672 OCR (work/djng/ocr/bpl1672.json) and writes a variants layer of the passages 1672 lacks. Claude Opus checks 40 boundaries against the OCR text (one small agent). Then mark the De officio rows whose Latin § falls in an addition (after the linking job now running).
2. Doubts: download the pages of the 28 places from Lund 1672 (samuelispufendor1672pufe) and Frankfurt 1706 (bub_gb_eLx22JS4RcAC). Crops of the three prints side by side; Claude Opus (one agent). The ligatures: 14 crops in the same batch.
3. Kennett: the 11 pages of the 5 unplaced notes and 12 calls (work/djng_en/img/K49); Claude Opus (one small agent).
4. Remap: after the flags job, split I.3.11, IV.8.11 and V.4.7 afresh, realign them, and requote the flags of the 70 units on the corrected Latin.
5. Rebuild; checks; version 1.1.

### J06. Hutcheson, Fable and Burnet letters: Mandeville 1725 and the Inquiry of 1725 ($2.5)

Items: 2.5 (B), 2.6 (A).

Value: The 15 Mandeville rows quote uncorrected OCR. Named by the user.

1. Download the cited leaves of the 1725 Fable (bim_eighteenth-century_the-fable-of-the-bees-o_mandeville-bernard_1725, about 12) to work/open_problems/dl/ or work/hutcheson_occasional/raw/MAN25.
2. Claude Sonnet transcribes the cited pages; Claude Opus checks them. A script replaces those pages in MAN25.json and the rows' source passages; read each row again.
3. Inquiry: a script sets the 19 rows of the Burnet letters against the 1725 readings in the Inquiry edition's variants layer; download the 1725 film OCR (bim_eighteenth-century_an-inquiry-into-the-orig_hutcheson-francis_1725) to confirm; note the rows whose wording is of 1726.
4. Versions of hutcheson-fable-1729 and hutcheson-burnet-letters-1735.

### J07. Millar, Ranks: the 1779 layer and the note marks ($2.0)

Items: 14.1 (A), 14.4 (B).

Value: Millar's last revision becomes visible; the note marks match the print.

1. A script writes the 310 places of work/millar_ranks/qc.json (r79) as a variants layer; Claude Opus checks 30.
2. Note marks: crops of the 235 anchors and their notes on the 1806 pages (57 images on disk, the rest from archive.org). Claude Sonnet reads, Claude Opus checks the 11 units with two notes under one mark.

### J08. Shared: gloss checks and dropped source labels ($4.5)

Items: 2.8 (A), 5.8 (A), 6.7 (A), 7.9 (A), 8.7 (A), 9.8 (A), 11.8 (A), 12.8 (A), 13.5 (A), 18.7 (A), 27.7 (A).

Value: About 1,500 glosses that no one checked, in ten editions.

1. Batches from the glosses layers: Kames Equity 410, Criticism 325, Law-Tracts 212, Sketches 159, Millar HV 110, System 96, Mackintosh 85, Turnbull Observations 75, Hutcheson occasional 26, the 35 restored Turnbull sources. Each item with its passage.
2. Claude Sonnet checks lemma, translation and source (3 readers); Claude Opus reads what it flags (one agent).
3. Claude Sonnet glosses the rest of the Quintilian passage (Criticism C20.s6.12) and screens the Sketches for French the vocabulary screen missed.
4. Script: put back the dropped labels where the context names the author (Equity 5, Mackintosh 11, De Lolme 26, Aurelius 4), on the model of hoc_gloss.py sources.

### J09. Mackintosh: the French of the Vindiciae, the Discourse of 1800, the Letter, the State of France, the sources ($5.0)

Items: 5.2 (B), 5.4 (B), 5.5 (B), 5.6 (A), 5.7 (B).

Value: The accents are named by the user; the 1800 rewording is Mackintosh's own.

1. Vindiciae: crops of the 25 French runs and the other French of the notes (about 30 pages; 22 leaves on disk, the rest from the ECCO film). Claude Sonnet reads, Claude Opus reads letter by letter where they differ.
2. Discourse: download the 1800 film leaves (about 80); Tesseract; a script collates with 1799; Claude Sonnet reads the differences on crops, Claude Opus checks; a layer "1800 edition" of Mackintosh's rewording beside Winch's additions. Notes 4 and 12 and the Greek of note 23 in the same batches.
3. Letter: the places where the OCR fails, read on the film images (28 on disk); Claude Sonnet, then Claude Opus.
4. State of France: Claude Opus reads pp. 519-522 again on the 4 images on disk.
5. Script: page leaves for the Montesquieu rows from the djvu.xml of the 1749 OCR; the Price rows set on the London 1789 film (archive.org).

### J10. Kames, Sketches: Harris's variants, the two 1788 copies, f and long s ($3.5)

Items: 7.2 (B), 7.3 (B), 7.5 (B), 7.7 (A), 7.8 (B).

Value: Checks the variants layer against the prints it describes.

1. Download the OCR of the Edinburgh 1774 vol. 2 and the 1778 vols. 1-4 (ECCO films). A script checks each Harris item: added in 1778 means absent in 1774 and present in 1778, and so on. Claude Opus reads the disagreements.
2. A script compares the two 1788 OCRs where both read words; Claude Opus reads the candidates on page images from archive.org.
3. A script lists words where f and long s give two words; Claude Sonnet reads them on crops, Claude Opus checks.
4. Place the 12 items and the 3 statements by hand; read the first lines of vol. II p. 439 and vol. IV p. 446.

### J11. Kames, Equity: the 480 OCR places, Lobban's references, four pages ($3.0)

Items: 6.2 (B), 6.4 (A), 6.5 (B).

Value: A full check of the places the sample left.

1. Download the pages of the 480 places (the two 1778 films). Line crops; Claude Sonnet (3 readers); Claude Opus checks the proposals.
2. A script maps Lobban's page references to units by the XML's page marks; the four heading notes go on the heading units once the viewer fix lands.
3. Read the first lines of vol. I pp. 104, 108, 256 and vol. II p. 1.

### J12. Pufendorf, De statu: Bohun's 1696 print, VI.7, divergences ($4.0)

Items: 10.5 (B), 10.6 (A), 10.8 (A).

Value: The English layer checked on its print; page breaks sure.

1. Download the 1696 film (bim_early-english-books-1641-1700_the-present-state-of-ger_pufendorf-samuel_1696, 239 leaves).
2. Claude Opus reads the 133 places of english_bohun.json (tcp) on crops (one agent). Claude Sonnet reads the page breaks (2 readers); Claude Opus checks the disagreements.
3. Script: fix the alignment of VI.7 pairs 13-15.
4. A divergence screen against Grotius and the Elementorum: Claude Sonnet screens, Claude Opus verifies.

### J13. Turnbull, Observations: the quotation marks ($1.5)

Items: 11.1 (B).

Value: Tells Moore's marks from Turnbull's.

1. quotes.json gives leaf and box for 231 of the 252 marks. Download the 39 missing leaves. Crops of each mark with its line; Claude Sonnet reads (one reader); Claude Opus checks every mark read as absent.
2. Restore the print: drop or list Moore's supplied marks, as the edition does for his other changes; changelog.

### J14. Hutcheson, System: pairs, mentions, variants, dedication ($2.0)

Items: 27.3 (A), 27.4 (A), 27.5 (A), 27.6 (A).

Value: Completes the parallels and the citations of the sources the collection holds.

1. Claude Sonnet reads the 40 Institutio pairs the editors name with no row; Claude Opus verifies.
2. A script finds the 37 mentions of Grotius, Pufendorf and Cumberland without rows and their cited §§; Claude Sonnet writes label-citation rows (model: Carmichael 1.4).
3. A script marks the Inquiry and Essay rows whose words change in the 1729, 1738 and 1742 variants layers.
4. Page labels for the unnumbered dedication pages in edition.json.

### J15. Grotius, DJBP: Greek, doubts, 1738, citations ($6.0)

Items: 34.1 (A), 34.2 (A), 34.3 (B), 34.4 (A).

Value: The Greek and the doubts touch the text; the rows complete the citations.

1. Crops of the 149 glossed Greek places and the 324 marks of doubt (scans on disk). Claude Sonnet first on the doubts (2 readers), Claude Opus on its proposals and on all the Greek (2 agents).
2. Read the two English places in the 1738 print (rightsofwarpeace00grot).
3. A script finds the 154 citations of Cicero and Seneca without rows; Claude Sonnet writes rows or label citations.

### J16. Heineccius: doubts, Greek, numerals, Pufendorf in Latin ($5.0)

Items: 33.1 (B), 33.2 (A), 33.3 (A), 33.5 (A), 33.6 (A).

Value: The Latin of DJNG now in the collection reaches 31 citations.

1. Read the six doubts in the Naples copy (bub_gb_QeiUgZDCT_4C) and the 16 Greek places on crops; Claude Opus.
2. A script builds the concordance of printed § numerals and links the cross-references.
3. Latin reuse pass against pufendorf-de-jure-naturae-1688 by script; Claude Sonnet reads the candidates. The Grotius mentions as citation rows.
4. Divergences against the Latin of 1688: Claude Sonnet screens, Claude Opus verifies.

### J17. Cumberland: doubts, Maxwell, alignment, mentions, divergences ($5.0)

Items: 32.3 (A), 32.4 (A), 32.5 (A), 32.7 (A), 32.8 (A), 32.9 (A), 32.10 (A).

Value: Settles the marks of doubt and the known misalignments.

1. Crops of the 41 marks of doubt and of Maxwell's scans 331-332; Claude Opus.
2. Realign II.24, V.51, V.56, V.58, VI.6-7; Claude Sonnet flags those units again.
3. A script finds the 14 mentions without rows; Claude Sonnet writes citation rows. A script places the 3 Burlamaqui phrases.
4. Claude Opus reads the Greek of II.24 and V.13.
5. Extend the divergence screen to all §§: Claude Sonnet screens, Claude Opus verifies.

### J18. Bayle: accents, Greek, tome II p. 255 ($1.0)

Items: 22.2 (B), 22.3 (A), 22.7 (B).

Value: Checks the 85 accents the vote turned down.

1. Crops of the 85 places from the scans on disk; Claude Opus.
2. The EEBO copy (695 leaves): read tome II p. 255 and the Greek of BAY86A scan 50 and BAY86B scan 379 beside the crops on disk.

### J19. Grotius, De veritate: the marks of doubt ($1.0)

Items: 24.4 (A).

Value: Settles 53 doubts, most in the Greek of the notes.

1. Crops from VER24 and VER24H on disk; Claude Opus reads the 53 places and the remarks in work/tr/VER24_check/.

### J20. Thomasius, Institutiones: doubts, Ahnert, citations ($2.0)

Items: 28.2 (B), 28.6 (B), 28.7 (A).

Value: Citation rows for 79 mentions.

1. Download the four pages and the OCR of the Halle 1702 printing (11224615bsb); Claude Opus reads the four places.
2. A script sets the flagged places beside the 1702 OCR; Claude Opus reads the cases where Ahnert may follow a later edition.
3. A script finds the Grotius and Pufendorf mentions; Claude Sonnet writes citation rows (Pufendorf against the Latin DJNG).

### J21. Hutcheson, Institutio: the 1742 copy, Greek, parallels ($3.5)

Items: 29.2 (B), 29.3 (B), 29.4 (B), 29.5 (A), 29.6 (A), 29.8 (B).

Value: Checks Turco's 1742 readings on a print.

1. Download the OCR of the Boston 1742 copy (philosophiaemora00hutc). A script checks Turco's 1742 readings and the flags; Claude Opus reads the doubtful places, the ten words and the Greek strings on its images and on 1787 scan 244.
2. A script lists the short bracketed comments; Claude Sonnet sorts them.
3. A parallel screen against the Inquiry and the Passions: Claude Sonnet, Claude Opus verifies.

### J22. Millar, Historical View: 1787 and 1790 ($3.5)

Items: 13.1 (B), 13.6 (B).

Value: Millar's lifetime texts of Books I-II as a layer.

1. Download the OCR of the 1787 and 1790 prints. A script collates Books I-II and keeps the places where the OCR reads real words; Claude Sonnet reads them on crops (3 readers), Claude Opus checks.
2. Read pp. 263 and 482 of vol. II and the contents page breaks on their images.

### J23. Aurelius: the single-film places, p. 249, note marks, advertisement ($2.0)

Items: 18.1 (B), 18.2 (A), 18.5 (B), 18.6 (A).

Value: Completes the check of 1742.

1. Crops of the 354 unread places (119 images on disk, the rest from the film); Claude Sonnet, Claude Opus checks.
2. Read p. 249; set the 1742 note marks by page by script; Claude Opus checks sample pages and reads the advertisement again.

### J24. Suárez: word breaks ($1.0)

Items: 3.6 (A).

Value: Finds the slips of the kind the flags quote.

1. A script lists split and joined words against the Latin vocabulary of the collection in the three texts; Claude Opus reads the candidates on crops of LEG12, DFI13, TRV21.

### J25. Bellarmine: a second Paris copy, alignment, Scripture rows ($2.0)

Items: 23.3 (B), 23.6 (A), 23.7 (A).

Value: May settle the cut-edge letters.

1. Check the three other 1620 copies on archive.org for the tome with De laicis. If one has it, Claude Opus reads the 87 supplied letters and the 34 doubts there.
2. Fix the four known misalignments; set the incoming Scripture rows to possible (script, Claude Sonnet).

### J26. Hutcheson, Synopsis: cuts and doubts ($1.0)

Items: 26.4 (A), 26.6 (B).

Value: Settles 15 doubts from a second copy.

1. Claude Opus reads the 8 cuts on the MET44 scans on disk.
2. Download the 15 pages from the 1749 copy (synopsismetaphys00hutc_0); Claude Opus reads them.

### J27. Thomasius, essays: I and J, the Summaria, incoming links ($1.5)

Items: 25.4 (A), 25.7 (A), 25.10 (A).

Value: Small corrections and new links.

1. A script lists the words in "I" in the Fraktur volumes; Claude Opus reads them on crops of MIT05, KIR25, REL24, HNR07.
2. Split the De crimine magiae Summaria and align the English side notes.
3. Screen the later texts of the collection against the six essays; Claude Sonnet reads the candidates.

### J28. Einleitung: the 1684 print, side-note spaces ($1.5)

Items: 15.2 (B), 15.4 (A).

Value: Answers whether 1684 revises the text.

1. A script sets the 1684 OCR (on disk) against the DTA text and lists passages in one print only; Claude Opus reads them on 1684 images from archive.org.
2. A script lists split words in the side notes; Claude Sonnet reads them on the scans on disk.

### J29. Kames, Criticism and Law-Tracts: page readings, contents, index ($0.7)

Items: 8.4 (B), 8.8 (A), 9.6 (B), 9.7 (B).

Value: Small and cheap.

1. Criticism: Claude Opus reads the five places again; a script links the index to units.
2. Law-Tracts: transcribe the two contents pages (Claude Sonnet, Claude Opus checks); read p. 318.

### J30. De Lolme: "sailed", French glosses ($0.5)

Items: 17.4 (A), 17.6 (A).

Value: Small and cheap.

1. Claude Opus reads the letter in the other two copies; Claude Sonnet glosses the French De Lolme does not translate.

### J31. Turnbull, Education for Life: the Principles rows, Miracles 1731 and 1732 ($1.0)

Items: 12.5 (B), 12.9 (A).

Value: Turnbull's revisions of the Miracles.

1. Add the 12 suggested rows to turnbull-principles-1740 (version 1.1).
2. A script collates the 1731 and 1732 OCR (on disk) with the text; Claude Sonnet reads the real-word differences on crops, Claude Opus checks; a variants layer.

### J32. Fordyce: page breaks ($1.7)

Items: 20.3 (B).

Value: Sure page breaks.

1. Crops of the first lines of each page (36 images on disk, the rest from the film); Claude Sonnet (2 readers), Claude Opus checks.

### J33. Turnbull, Principles: contents, divergences from Hutcheson ($2.5)

Items: 21.4 (A), 21.6 (A).

Value: A screen the plan named and did not run.

1. Set "CHAP." in the contents headings.
2. Divergence screen against the Inquiry, the Passions and the System: Claude Sonnet screens, Claude Opus verifies.

### J34. Elementorum: preface paragraphs, divergences ($3.0)

Items: 31.2 (A), 31.6 (A).

Value: A screen over all §§.

1. Claude Opus marks the paragraphs of the six preface pages; new ids, old ids as aliases (MAJOR version).
2. Extend the divergence screen to all §§: Claude Sonnet screens, Claude Opus verifies.

### J35. Viewer: § 0 units and the Burnet table's link label ($0.0)

Items: 2.7 (A), 3.5 (A).

Value: Small; waits for the heading-unit fix now running.

1. A label and cite form for units before § 1 (FORMAT.md and app.js).
2. The link button of a table to itself shows the row's family label.

### J36. Einleitung: first reading of translation flags ($20.0)

Items: 15.5 (A).

Value: The one large job: no flags exist for this edition.

1. Batches of the aligned German and English (about 2.5 times the Jus feciale); prompt on the model of TRANSLATE_CHECK_PROMPT_JFD.md.
2. Claude Sonnet (about 30 readers); the omission flags and severity 3 checked against the alignment by script; Claude Opus on severity 3 (one agent).

Total of all jobs: $110.9. Without J36 (the Einleitung flags): $90.9.

## Questions for the user (class C)

- 2.3 Hutcheson, Correspondence and Occasional Writings, "Misprints of the prints are kept as printed ...": Keep the print's misprints as printed (the collection's rule), or add an emendation layer?
- 2.4 Hutcheson, Correspondence and Occasional Writings, "The Glasgow prints of 1750 and 1772 and ...": Scope: record the readings of the posthumous prints (Glasgow 1750 and 1772, London 1774)? Their OCR is on disk; about $3.
- 3.4 Suárez, De legibus, Defensio fidei, De triplici virtute, "The words the translators supply stay in their ...": Editorial: keep the translators' supplied words in square brackets, or mark them as a layer?
- 5.9 Mackintosh, four writings, "Writers Mackintosh quotes who are not in the ...": Scope: add the writers Mackintosh quotes (Calonne, Mirabeau, Rousseau, Helvétius, Milton, Bacon, Lucan) as source texts?
- 6.3 Kames, Principles of Equity 1778, "Kames's Latin is kept as printed where the ...": Keep the print's misprints as printed (the collection's rule), or add an emendation layer?
- 6.8 Kames, Principles of Equity 1778, "The writers Kames cites most (Stair, Dirleton, Fountainhall, ...": Scope: add Stair, Dirleton, Fountainhall, Voet, Bacon or the English reports as source texts?
- 7.6 Kames, Sketches of the History of Man 1788, "Kames's quotations keep the spelling of 1788, its ...": Keep the print's misprints as printed (the collection's rule), or add an emendation layer?
- 7.10 Kames, Sketches of the History of Man 1788, "The writers Kames draws on most (Montesquieu, Hume, ...": Scope: add Montesquieu, Hume, Robertson and the others as source texts? Hume and Montesquieu are reachable (ECCO-TCP; archive.org OCR on disk).
- 8.3 Kames, Elements of Criticism 1785, "Slips of the 1785 print and Kames's misquotations ...": Keep the print's misprints as printed (the collection's rule), or add an emendation layer?
- 9.3 Kames, Historical Law-Tracts 1792, "Slips of 1792 itself stay as printed, among ...": Keep the print's misprints as printed (the collection's rule), or add an emendation layer?
- 10.2 Pufendorf, De statu imperii Germanici 1667, "VI.6 (p. 161): the print reads "liberalitate" under ...": Keep "liberalitate" as printed (VI.6), or emend to "libertate"?
- 10.3 Pufendorf, De statu imperii Germanici 1667, "I.1: the print has Germany bounded "ad Orientem ...": Keep the print's "ad Meridiem Rheno" (I.1), or follow the editio posthuma?
- 10.4 Pufendorf, De statu imperii Germanici 1667, "Seidler's English of the editio posthuma's changes (79 ...": Scope: the 1706 editio posthuma is on archive.org (bub_gb_AksQ4N0BfhYC, 265 leaves). Transcribe it (about $35) to give Seidler's English a Latin base?
- 10.9 Pufendorf, De statu imperii Germanici 1667, "No reuse table. The texts Pufendorf names (Tacitus, ...": Scope: add Tacitus's Germania, Hippolithus a Lapide or Conring as source texts?
- 11.3 Turnbull, Observations upon Liberal Education 1742, ""found" (P1.98, "must not the instruments and utensils ...": Keep "found" as printed (P1.98), or emend to "sound"?
- 11.4 Turnbull, Observations upon Liberal Education 1742, "Quotations stay as Turnbull prints them, where they ...": Keep Turnbull's quotations as printed where they differ from their sources?
- 11.5 Turnbull, Observations upon Liberal Education 1742, "The reuse screen takes four passages of the ...": Scope: add Shaftesbury's Characteristicks (archive.org OCR) so the four passages can point to him?
- 12.4 Turnbull, Education for Life, "The print's own misprints stay where the editors ...": Keep the print's misprints as printed (the collection's rule), or add an emendation layer?
- 12.6 Turnbull, Education for Life, "Only Turnbull's parts of the Three Dissertations, the ...": Scope: add the translations and the rest of the Treatise on Ancient Painting?
- 13.3 Millar, Historical View 1803, "Restore or keep: wording and spellings Liberty Fund ...": Restore or keep: accept the line drawn between restored wording and kept corrections, or review it?
- 13.4 Millar, Historical View 1803, "1803 differs from 1787 and 1790 in places ...": Editorial: emend 1803 from 1787 and 1790 where 1803 looks like a misprint?
- 14.2 Millar, Distinction of Ranks 1806, "1806's own misprints stay where Garrett keeps them ...": Keep the print's misprints as printed (the collection's rule), or add an emendation layer?
- 14.6 Millar, Distinction of Ranks 1806, "The Greek (Herodotus, Aristotle, Homer) is printed with ...": Policy: keep the Greek as printed or correct its accents?
- 15.1 Pufendorf, Einleitung 1682, "The licence: the TEI header of the DTA ...": Licence: ask the DTA which licence holds, or keep CC BY-SA 4.0 as the TEI header gives it?
- 15.6 Pufendorf, Einleitung 1682, "The Errata are not applied. The Register keeps ...": Policy: apply the Errata or not? The Register spacing is a script fix either way.
- 17.1 De Lolme, Constitution of England 1784, "The base is London 1784, De Lolme's own ...": Scope: the French of 1771 (archive.org constitutiondel02lolmgoog). Transcribe it as a text of the collection (about $30)?
- 17.3 De Lolme, Constitution of England 1784, "1784's misprints that Lieberman keeps stay where the ...": Keep the print's misprints as printed (the collection's rule), or add an emendation layer?
- 17.5 De Lolme, Constitution of England 1784, "Where a note mark of the print stands ...": Editorial: keep both stops where a note mark stood between them, or keep one?
- 17.7 De Lolme, Constitution of England 1784, "Montesquieu, Blackstone, Rousseau, Hume and Livy, whom De ...": Scope: add Montesquieu, Blackstone, Rousseau, Hume or Livy as source texts?
- 18.4 Marcus Aurelius, Meditations 1742, "Restore or keep: 20 spellings the editors modernized ...": Restore or keep: accept the line drawn between restored wording and kept corrections, or review it?
- 19.4 Kames, Essays 1779, "90 slips of the XML corrected on the ...": Policy: keep the word divisions that stand in 1751 and 1758?
- 19.6 Kames, Essays 1779, "Kames argues with Hume, Clarke, Wollaston, Butler, Locke ...": Scope: add Hume's Treatise and Enquiry (ECCO-TCP) and the others as source texts?
- 20.2 Fordyce, Elements 1754, "B1.4.3: Kennedy prints "repelled by such as are ...": Editorial: B1.4.3 restored as printed, defective. Keep?
- 20.6 Fordyce, Elements 1754, "No reuse table: the writers Fordyce names (Butler, ...": Scope: add Butler, Clarke or Wollaston as source texts?
- 21.2 Turnbull, Principles 1740, "Restore or keep: a change of wording or ...": Restore or keep: accept the line drawn between restored wording and kept corrections, or review it?
- 21.5 Turnbull, Principles 1740, "Long paragraphs are not split: C4.6.3 has 26,689 ...": Editorial: split long paragraphs such as C4.6.3 into units?
- 22.8 Bayle, Commentaire philosophique, "The English layer leaves out the notes of ...": Scope: add the 1708 translator's notes, or the front matter, to the English layer?
- 22.9 Bayle, Commentaire philosophique, "Bayle's sources (Augustine's letters, the Fathers, Maimbourg, the ...": Scope: add Augustine's letters or Locke's Epistola as source texts?
- 23.5 Bellarmine, De laicis and Tractatus, "The Hebrew of coll. 507-508 is set left ...": Editorial: keep the Hebrew reversed, or keep the print's order?
- 23.8 Bellarmine, De laicis and Tractatus, "Scripture, the Fathers, the councils, canon law and ...": Scope: add Barclay's De potestate papae 1609 (archive.org, Google scan and EEBO film) as a source? About $3 on its OCR.
- 24.2 Grotius, De veritate 1724, "The English layer is the London printing of ...": Scope: Clarke's English is not in the OLL S3 list; an ECCO film of an English translation of 1711, probably Clarke's first edition, is on archive.org. Keep the 1829 text, or build Clarke from the film?
- 24.5 Grotius, De veritate 1724, "Grotius's own edition (Paris 1640) is not transcribed. ...": Scope: collate a lifetime print of Grotius (Oxford 1639 or 1650, EEBO films on archive.org)? No Paris 1640 found.
- 25.2 Thomasius, six essays, "The German versions of An haeresis (1705) and ...": Scope: the German De crimine magiae (Kurtze Lehr-Sätze, 1703/1704) is on archive.org (10133195bsb, 107 leaves). Transcribe it (about $15)? No German An haeresis found.
- 26.5 Hutcheson, Logic, Synopsis, De socialitate, "The errata of the Synopsis (scan 8) are ...": Policy: apply the errata of the Synopsis or not?
- 27.1 Hutcheson, System 1755, "The base is the Liberty Fund text from ...": Scope: transcribe the System from the 1755 scan (about 800 pages, about $100) for a print base with italics?
- 28.1 Thomasius, Institutiones 1688, ""Deus" set in small capitals inside italic passages ...": Editorial: write "Deus" in small capitals as DEUM or as Deum throughout?
- 28.5 Thomasius, Institutiones 1688, "The later editions (Halle 1694 to 1730) were ...": Scope: collate the editions of 1694 to 1730 (scans listed in the plan)?
- 30.1 Carmichael, Supplementa 1724, "The 1724 print heads the observation on I.7 ...": Editorial: move the observation to I.7.3 as Silverthorne numbers it, against the print's "§ II."?
- 30.4 Carmichael, Supplementa 1724, "The editors give Carmichael's cross-references as their own ...": Editorial: convert the editors' cross-references to Carmichael's chapters, or keep them as printed?
- 31.3 Pufendorf, Elementorum 1672, "The English layer is Behme's revision of Oldfather ...": Scope: a Carnegie scan is on archive.org (in.ernet.dli.2015.89799, volume not checked). Use Oldfather 1931 beside Behme?
- 31.4 Pufendorf, Elementorum 1672, "Hobbes is not in the collection. Pufendorf names ...": Scope: add Hobbes (EEBO-TCP has Leviathan and De corpore politico in English) as a source text?
- 31.5 Pufendorf, Elementorum 1672, "The first edition (The Hague 1660, MDZ bsb10565726) ...": Scope: collate the Jena 1669 reprint "ad exemplar Hagiense" (archive.org) for the text of 1660?
- 32.1 Cumberland, De legibus naturae 1672, "Hobbes is not in the collection. Cumberland argues ...": Scope: add Hobbes as a source text?
- 32.2 Cumberland, De legibus naturae 1672, "The Berkeley copy lacks the Prolegomena; they come ...": Scope: collate Lübeck 1683 or Dublin 1720 (both on archive.org)?

## Notes

- Searched on archive.org with no result: Pufendorf DJNG Frankfurt 1694 and a second Amsterdam 1688; De statu Geneva 1667; Kames Equity 1760, Law-Tracts 1776, Essays 1779; a second 1742 Observations; the Aberdeen theses; a second Dublin Weekly Journal; Le Bachelet 1913; Hutcheson Logic 1756, the oration of 1730 and the Institutio of 1745; Suárez Coimbra 1621; a second Le Clerc 1724; Thomasius's Latin adiaphora disputation of 1695; De Lolme's French of 1771 (found only the Google scan the plan names).
- Found on archive.org and used in the plan: the Fable 1725 film, the Inquiry 1725 film, Bohun 1696 (EEBO film), the Synopsis 1749, Thomasius Institutiones 1702 (BSB), the Institutio 1742 (Boston and ECCO), The Rights of War and Peace 1738, the Sketches 1774 and 1778 films, Millar 1787 and 1790 films, Essays 1758 and Law-Tracts 1761, Price London 1789, three more Bellarmine 1620 copies, the EEBO Bayle 1686. Found and left to the user (C): the De statu editio posthuma 1706, Barclay 1609, the German De crimine magiae 1703/1704, Cumberland 1683 and 1720, the Elementorum of Jena 1669, a Carnegie Elementorum scan, Clarke's Grotius of 1711.
- Not in work/ but reachable: Hume's Treatise, Enquiry and History in ECCO-TCP; Hobbes's Leviathan and De corpore politico in EEBO-TCP. The Latin De cive is not in the TCP list.
- The two items being fixed now by other agents (1.7, 1.8) touch 6.4 (Lobban's notes on headings) and 35.2 (De officio rows on Barbeyrac). Their jobs wait for those fixes.
- J05 step 4 (requoting the flags of 70 units) and J17 step 2 (flagging realigned units) wait for the second reading of the flags.
