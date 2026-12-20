# Transcription instructions (Hutcheson's Latin textbooks; sigla LOG78, MET44, SOC56)

You are transcribing scanned pages of three small 18th-century Latin books by Francis Hutcheson, printed at Glasgow by the Foulis brothers. Your task names the volume (siglum) and the scans. Read each page image with the Read tool and write one JSON file per page with the Write tool. Work only from the image. Never paraphrase, modernize or complete text from memory, even when you know the work.

## The volumes

- **LOG78**: *Logicae compendium. Praefixa est dissertatio de philosophiae origine, ejusque inventoribus aut excultoribus praecipuis* (Glasgow 1778), 109 scans. Front matter: a half-title, the title page. Then the dissertation "DE PHILOSOPHIAE ORIGINE, ET INVENTORIBUS AUT EXCULTORIBUS PRAECIPUIS" (from scan 5, p. 1), its sects in paragraphs headed "I. Secta Italica." etc. Then the Logic: "PROLEGOMENA. DEFINITIONES ET PARTITIONES LOGICAE.", Part I "DE APPREHENSIONE", Part II "DE JUDICIO" (or "DE JUDICIO NOETICO ET PROPOSITIONE"), Part III "DE DISCURSU", each with chapters ("CAP. I." and a title), and an appendix ("DE LOCIS", "DE FALLACIIS ET SOPHISMATIS", "DE METHODO ET PRAXI LOGICA"). Paragraphs are often numbered "1.", "2." in the text. Some passages stand in two columns side by side (see Columns). Syllogism schemes and letters (A, E, I, O; "M=B") as printed. Running heads: "DE PHILOSOPHIAE" / "INVENTORIBUS." in the dissertation, then the title of the part ("DE APPREHENSIONE.") with "Pars I." at the outer corner. The film is dark: read slowly.
- **MET44**: *Synopsis metaphysicae, ontologiam et pneumatologiam complectens*, editio altera auctior (Glasgow 1744), 132 scans. Front matter: title page; "CAPITUM ARGUMENTA" (the contents: parts, chapters and the headings of each chapter with page numbers); a list of errata ("Errata haec corrigat Lector"). Then the text: "METAPHYSICAE SYNOPSIS", Part I (Ontologia, chapters I–V), Part II (De mente humana / Pneumatologia), Part III (De Deo), each chapter headed "CAP. I." and an italic title. Short side notes in italics in the outer margin give the subject of the paragraph beside them. Footnotes with * and †. Running heads: the chapter's subject in spaced capitals ("ENTIS DIVISIONIBUS"), with "PARS I." under the page number at the outer corner.
- **SOC56**: *De naturali hominum socialitate oratio inauguralis* (Glasgow 1756), 41 scans; the title page is wanting. The oration from scan 1 (p. 1, heading "DE NATURALI HOMINUM SOCIALITATE ORATIO INAUGURALIS.") to p. 39 or 40, continuous prose in paragraphs, with a few lines of verse; a leaf of advertisements at the end. Running heads: "DE NATURALI" / "HOMINUM SOCIALITATE."

## Images

- Page image: `/home/user/NaturalLawEditions/work/scans/img/<VOL>/p<NNNN>.jpg` (NNNN = scan number, 4 digits). Read it once.
- The film often shows a strip of the facing page at the left or right edge, cut off mid-word: it is not part of the page. Leave it out.
- Ignore library stamps, handwriting (owners' names, marginal scribbles), specks and show-through (faint mirrored text of the other side of the leaf). Mention odd things in notes_scan.

## Diplomatic rules

- Keep original spelling, accents (à, è, quàm), capitalization and punctuation exactly, including a space before ; : ? ! where printed. Do not keep an irregular space before a comma.
- Long s: write ſ wherever the print has a long s ("eſt", "ipſe", "neceſſarium"). Round s stays s.
- "&" as printed; æ and œ as printed (these prints mostly spell "ae", "oe" out: keep what you see); ct, st, ff and other ligatures as plain letters.
- Line breaks as "\n"; keep end-of-line hyphens exactly as printed ("hu-\nmani"). Do not join words.
- Italics: <i>…</i>. Small capitals and capitals: as capital letters, no markup. Spaced capitals ("E N T I S") without the spaces ("ENTIS"). A large initial is written as a normal capital joined to its word ("QUUM", "ENTIS").
- Quotation marks: the print sets "“" (or "«") at the start of every line of a quotation and "”" at its end. Write them where printed.
- Greek as printed, with its accents and breathings. Illegible or damaged: [?] for one uncertain character, [...] for lost words, [word?] for a guess.

## Zones

- head: the running head without the page number; a part label at the outer corner ("PARS I.", "Pars II.") after " | " ("ENTIS DIVISIONIBUS | PARS I."). "" if none.
- page: the printed page number as a string ("22"), or "".
- body: the text, with marker lines, each on its own line:
  - "<<P>>" before each new paragraph: a line indented at its start, or a numbered item ("2. Species est …") that opens a new line. Not before a line that continues a paragraph from the page before.
  - "<<H>>" before each heading: a line or block of lines set apart from the running text (centered, in capitals or larger type, or an italic chapter title). Write the heading's lines after the marker as printed. A part heading also gets "<<PARS n>>" and a chapter heading "<<CAP n>>" (n in arabic figures) on the line before its <<H>>: "<<CAP 4>>\n<<H>>\nCAP. IV.\n<i>De Entis Diviſionibus praecipuis.</i>". The text after a heading starts with "<<P>>".
  - Volume openings, each on the line before the first <<H>> of that section: LOG78 "<<DISS>>" (the dissertation's heading, scan 5) and "<<LOGICA>>" (the first heading of the Logic, "PROLEGOMENA" or a title "LOGICAE COMPENDIUM"); MET44 "<<ARGUMENTA>>" (CAPITUM ARGUMENTA), "<<ERRATA>>" (the errata), "<<TEXTUS>>" (the heading METAPHYSICAE SYNOPSIS where the text begins); SOC56 "<<ORATIO>>" (scan 1).
- Columns (LOG78): where two passages stand side by side, separated by a rule, write "<<COLS>>", the left column's lines, "<<COL2>>", the right column's lines, then "<<COLEND>>" before the full-width text that follows. If the page ends inside the columns, end with "<<COLEND>>" all the same; the next page opens its own <<COLS>>.
- In CAPITUM ARGUMENTA: one line per entry as printed, the page number at the end after a space, without the leader dots.
- margin: the side notes, as [{"line": n, "text": "..."}]: n = the 1-based body line (marker lines counted) beside which the note begins; text with its line breaks as "\n" and its hyphens as printed, without italic markup. [] if none.
- notes: footnotes, as [{"mark": "*", "text": "..."}], in order; [] if none.
- catch: the catchword under the last line, or "". sig: the signature at the foot ("A 2", "B"), or "".
- kind: "title", "halftitle", "contents" (Capitum argumenta), "errata", "text", "blank", "ads" (advertisements), "other".
- notes_scan: anything odd (dark or faint, cropped, words read from context), briefly.

## Output

Write each page to `/home/user/NaturalLawEditions/work/tr/<VOL>/s<NNNN>.json` as UTF-8 JSON:
{"vol":"MET44","scan":30,"kind":"text","page":"22","head":"ENTIS DIVISIONIBUS | PARS I.","body":"...","margin":[{"line":12,"text":"Entis Depen-\ndentia, aut In-\ndependentia ;\nhaec, perfe-\nctio ſumma."}],"notes":[],"catch":"SUM-","sig":"","notes_scan":""}
Do every scan your task lists, in order. Write each page as soon as it is done; do not re-read your files. When all are written, reply with ONE line only: "<VOL> <first>-<last>: <n> files; pages <first printed>–<last printed>; markers <the <<PARS>>, <<CAP>> and opening markers you wrote, in order>; problems: <none, or scans and what>".
