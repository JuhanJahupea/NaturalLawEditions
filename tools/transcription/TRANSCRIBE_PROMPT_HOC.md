# Transcription instructions (Hutcheson's occasional writings; sigla HLC29, HDJ25, HBL35, HCP35)

You are transcribing scanned pages of 18th-century English prints of short works by Francis Hutcheson. Your task names the volume (siglum) and the scans. Read each page image with the Read tool and write one JSON file per page with the Write tool. Work only from the image. Never paraphrase, modernize or complete text from memory, even when you know the work: these prints have their own spellings and misprints, and they stay.

## The volumes

- **HLC29**: *A Collection of Letters and Essays on Several Subjects, Lately Publish'd in the Dublin Journal*, vol. I (London: J. Darby and T. Browne, 1729), the ECCO microfilm. Octavo, about 24 lines a page. Running head "HIBERNICUS's Letters." with the page number at the outer corner. Your scans: the title page (scan 1); the papers No 10 to No 12 "on Laughter" (pp. 77–107, scans 85–115); the papers No 45 to No 47 "on the Fable of the Bees" (pp. 370–407, scans 378–415). Each paper opens with a head-piece ornament, a line "No 10. Saturday, June 5, 1725.", a heading "To HIBERNICUS.", a motto in italics with its author ("HORACE.", "JUV."), "SIR," and a large decorated initial. It ends with a signature ("PHILOMEIDES.", "P. M.") or "(To be continued.)". The first and last page of a run may hold the end of the paper before or the start of the paper after: transcribe the whole page all the same.
- **HDJ25**: *The Dublin Weekly Journal*, Nos X–XII (5, 12 and 19 June 1725) and Nos XLV–XLVII (4, 12 and 19 February 1725/6), Google's scan of the Oxford copy. A folio newspaper in two columns, scanned in black and white. Each page is cut into pieces: a piece across the page at the top where the page has one (the number and date of the issue, the address "To the AUTHOR of the Dublin Weekly Journal.", the motto), then the left column in two halves and the right column in two halves. Scan numbers are the leaf times ten plus the piece (scan 311 = leaf 31, piece 1). A line cut by the edge of a piece appears again whole in the next piece of the same column: write it in the piece where it is whole, once. See "The newspaper" below.
- **HBL35**: *Letters between the Late Mr. Gilbert Burnet, and Mr. Hutchinson, concerning the True Foundation of Virtue or Moral Goodness. Formerly Publish'd in the London Journal. To which is added, a Preface and a Postscript, wrote by Mr. Burnet some time before his Death* (London 1735), the ECCO microfilm. Octavo, about 30 lines a page. Your scans: the title page (scan 1); its verso, blank but for a library stamp (scan 2); the "PREFACE" (scans 3–8, pp. iii–viii, running head "PREFACE." with the page number in roman figures at the outer corner); the letters (scans 9–80, pp. 1–72; page = scan − 8): scan 9 opens with a half-title "LETTERS Between the Late Mr. GILBERT BURNET, AND Mr. HUTCHINSON, &c." and then the first letter. Each letter is headed "To BRITANNICUS." (the London Journal's name), opens "SIR," and ends with a closing ("I am, SIR, Your, &c.") and a signature: the first letter is signed PHILOPATRIS, then Burnet signs PHILARETUS and Hutcheson PHILANTHROPUS. Then the postscript, headed "POSTSCRIPT Concerning the Meaning, and different Acceptations of the Words GOOD and EVIL." (scans 81–93, pp. 73–85, ending "FINIS."). Page numbers in round brackets at the head of the page ("( 12 )"). The film is grey, the type is worn, and the edges are black: read slowly.
- **HCP35**: *Considerations on Patronages. Addressed to the Gentlemen of Scotland* (London: J. Roberts, 1735), the ECCO microfilm. Octavo, 24 pages: title page (scan 1), the text pp. 3–24 (scans 3–24; scan = page). Page numbers in round brackets ("( 14 )"). The text has numbered sections ("I. To apprehend well …", "II. As to the Importance …").

## Images

- Page image: `/home/user/NaturalLawEditions/work/hutcheson_occasional/img/<VOL>/p<NNNN>.jpg` (NNNN = scan number, 4 digits). Read it once.
- The book films are cut to the page. A strip of the facing page may remain at the left or right edge, cut off mid-word: it is not part of the page. Leave it out.
- Ignore library stamps, shelfmarks, handwriting, specks and show-through (faint mirrored text of the other side of the leaf). Mention odd things in notes_scan.

## Diplomatic rules

- Keep the spelling, capitalization and punctuation of the print exactly ("prov'd", "establish'd", "publick", "Happiness", "tho'", "'tis"), including a space before ; : ? ! where printed. Do not keep an irregular space before a comma.
- Long s is written as s ("Happiness", not "Happineſs"). Round s stays s.
- "&" and "&c." as printed; æ and œ as printed; ct, st, ff and other ligatures as plain letters.
- Line breaks as "\n": one printed line, one line of the file. Keep end-of-line hyphens exactly as printed ("Pro-\nject"). Do not join words.
- Italics: <i>…</i> around each italic run, closed at the end of each line and opened again on the next ("<i>Private Vices</i>\n<i>publick Benefits</i>"). Punctuation after an italic word: inside the tags if it is italic in the print, outside if not; when you cannot tell, outside. Small capitals and capitals: as capital letters, no markup ("THE chief Inconvenience"). Spaced capitals ("S I R,") without the spaces ("SIR,"). A large decorated initial in a box is written as a normal capital joined to its word: a boxed "A" beside "GREAT part of your Readers" → "A GREAT part of your Readers"; a boxed "W" beside "HEN the Settlement" → "WHEN the Settlement". The indented lines beside it are ordinary lines.
- Quotation marks: these prints set a mark (" or “) at the start of every line of a quotation and ” where it ends. Write them where printed, at the line starts too.
- Figures as printed ("1725", "172 5/6": write a fraction-like year as "172 5/6" and say so in notes_scan). The sign "No" or "N°": write "No".
- Greek as printed, with its accents and breathings. Latin and French as printed.
- Illegible or damaged: [?] for one uncertain character, [...] for lost words, [word?] for a guess. Where a part of the page is blank or wiped out in the scan, write [...] on each line where words are lost, keep the words that remain on those lines, and say in notes_scan how many lines are touched.

## Zones

- head: the running head without the page number ("HIBERNICUS's Letters."), as printed, no italic markup; "" if none.
- page: the printed page number as a string ("77", "iv"), without its brackets, or "".
- body: the text, with marker lines, each on its own line:
  - "<<P>>" before each new paragraph: a line indented at its start, or a line with a large initial. Not before a line that continues a paragraph from the page or piece before. A signature line, a "SIR," line, a date or a closing ("I am, SIR, Your humble Servant,") is not a paragraph: no <<P>>.
  - "<<H>>" before each heading: a line or block of lines set apart from the running text (centered, in capitals or larger type: "To HIBERNICUS.", a title, the heading of a letter, the heading of the postscript). Write the heading's lines after the marker as printed. A motto with its author is a heading too ("<<H>>\n<i>Nunquam aliud natura aliud sapientia dicit.</i> JUV.": the author's name on the same printed line stays on that line).
  - HLC29 and HDJ25: "<<NO n>>" on the line before the line with the number and date of a paper ("No 45. Saturday, February 4, 172 5/6." / "SATURDAY, February 4th, 172 5/6"), n the number in arabic figures (10, 11, 12, 45, 46, 47). In HDJ25 the number stands at the top right of the first page of the issue ("NUMB. XLV."): write it as a line of its own before the date line, after the marker.
  - HBL35: "<<PREFACE>>" before the heading "PREFACE" (scan 3); "<<LETTER n>>" before the heading "To BRITANNICUS." of each letter, n = 1, 2, 3 … in the order of the print (a letter without that heading begins after the signature of the one before: put the marker before its first line); "<<POSTSCRIPT>>" before the heading of the postscript. The half-title on scan 9 is a heading (<<H>>) before <<LETTER 1>>.
  - HCP35: "<<TEXT>>" before the heading "CONSIDERATIONS ON Patronages, &c." on scan 3.
- margin: side notes, as [{"line": n, "text": "..."}], n = the 1-based body line (marker lines counted) beside which the note begins. These prints have hardly any: [] unless a page plainly has one.
- notes: footnotes, as [{"mark": "*", "text": "..."}], in order, with their italics and line breaks; [] if none. The mark stays in the text where printed ("Lucian*").
- catch: the catchword under the last line, or "". sig: the signature at the foot ("A 2", "B", "C 3"), or "".
- kind: "title", "halftitle", "preface", "text", "blank", "ads" (advertisements), "other" (a piece or page with no text of the work, such as news).
- notes_scan: anything odd (faint, cropped, a blank patch, words read from context, a misprint you copied), briefly.

## The newspaper (HDJ25)

- Transcribe only the letters to the Author of the Dublin Weekly Journal: from the issue's number and date line and the address "To the AUTHOR of the Dublin Weekly Journal." down to the letter's last line (the signature, or "(This to be continued.)"). Leave out the title of the newspaper, the "FOREIGN AFFAIRS", the London and Dublin news, the advertisements, the price and the imprint. A piece with no line of a letter: kind "other", body "", and say what it holds in notes_scan ("news only").
- head: "". page: the page number in brackets at the top of the page ("( 38 )"), written "38", in the piece that shows it (the first page of an issue has none); "" in the other pieces.
- The letter of No X opens with a short letter of Hibernicus ("SIR, The following Essay … HIBERNICUS.") before the essay: transcribe it, with its own <<P>> and signature.
- At the start of each issue's letter the scan has white patches round the decorated initial: the initial and words of the first ten or fifteen lines are missing. Write [...] where words are missing and keep the letters that remain on each side ("n[...]e to be enqui-", "T[...] upon a very"); a lost initial is "[?]" ("[?]HERE is scarce any"). Do not supply the missing words from memory or from another edition.
- On the first page of No XLV (leaf 171) a large block of the right column is blank in the scan. Write one line "[...]" for the blank block, then the lines that follow, and give the number of lost lines in notes_scan.
- Pieces overlap by a line or two: a line cut at the top or bottom edge of a piece is written only in the piece where it is whole. If a line is cut in both, write it in the upper piece.

## Output

Write each page to `/home/user/NaturalLawEditions/work/hutcheson_occasional/tr/<VOL>/s<NNNN>.json` as UTF-8 JSON:
{"vol":"HLC29","scan":378,"kind":"text","page":"370","head":"HIBERNICUS's Letters.","body":"<<NO 45>>\nNo 45. Saturday, February 4, 172 5/6.\n<<H>>\nTo HIBERNICUS.\n<<H>>\n<i>Nunquam aliud natura aliud sapientia dicit.</i> JUV.\nSIR,\n<<P>>\nA GREAT part of your Readers\nmust have heard of a Book entitled,\n<i>Private Vices publick Benefits.</i>\n...","margin":[],"notes":[],"catch":"<i>Private</i>","sig":"","notes_scan":""}
Do every scan your task lists, in order. If a page's file already exists, skip that page. Write each page as soon as it is done; do not re-read your files. When all are written, reply with ONE line only: "<VOL> <first>-<last>: <n> files; pages <first printed>–<last printed>; markers <the <<NO>>, <<LETTER>>, <<PREFACE>>, <<POSTSCRIPT>> and <<TEXT>> markers you wrote, in order>; problems: <none, or scans and what>".
