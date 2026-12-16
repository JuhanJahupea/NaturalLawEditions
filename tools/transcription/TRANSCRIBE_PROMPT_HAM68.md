# Transcription instructions (Grotius, *De jure praedae commentarius*, ed. Hamaker, The Hague 1868; siglum HAM68)

You are transcribing scanned pages of a 19th-century print of a Latin work: *Hugonis Grotii De jure praedae commentarius. Ex auctoris codice descripsit et vulgavit H. G. Hamaker* (The Hague: Martinus Nijhoff, 1868), a Google scan on archive.org. Octavo pages of about 28 lines, bitonal images. Read each page image with the Read tool and write one JSON file per page with the Write tool. Work only from the image. Never paraphrase, modernize or complete text from memory, even when you know the work.

## The book
- Scan 20: the last page of Hamaker's Latin preface (page XII). Its foot lists corrections to the print ("p. 242. vs. 32. ...", "INPERUNTUR | INSERUNTUR").
- Scans 25–365: the text, pages 1–341. Running head "DE JURE PRAEDAE. CAP. VII." with the page number. Fifteen chapters. A chapter opens with a centred heading "CAPUT II." and its title in capitals and small capitals ("PROLEGOMENA, IN QUIBUS REGULAE IX ET LEGES XIII."), often followed by further heading lines ("QUAESTIO VI.", "ART. I. QUAE SIT JUSTA MATERIA ..."). Chapter I begins with the work's title ("HUGONIS GROTII LIBER DE JURE PRAEDAE.").
- Side notes in italic stand in the outer margin beside the line where they apply: "Ordo.", "Regula I.", "Lex III.", "Artic. II.", "Anno 1581.", "Pars II.". They mark Grotius's divisions. Transcribe every one.
- Footnotes: Grotius's citations, set in small type under a short rule, each opening with a superior figure ("¹ Summ. Ang. in v. Bellum. n. 8."). The figures restart on each page. Hamaker's own additions inside the notes stand in square brackets ("[p. 1139. 1. vs. 21.]", "[D. 47. 10. 11.]"): keep them exactly as printed.
- Scans 367–383: "DOCUMENTA" (pages 343–359): Grotius's list of the documents he meant to append, then documents printed by Hamaker, with headings such as "V. Epistola Senatus Malaccensis. A. 1603. Mart. 9.".
- Ignore the "Digitized by Google" mark at the foot of the page.

## Images
- Page image: `/home/user/NaturalLawEditions/work/scans/img/HAM68/p<NNNN>.jpg` (NNNN = scan number, 4 digits). Read it once.
- Where letters are lost at a cropped edge or in a speck, write the letters you see and [?] for each lost letter; give a guess as [word?]. Note it in notes_scan.

## Diplomatic rules
- Keep the spelling, accents ("idém", "quàm" if printed), capitalization and punctuation as printed. Write no space before , . ; : ? ! (the print's thin spaces before punctuation are not kept).
- "j" and "v" as printed ("jure", "ejus"); æ and œ only where the print sets the ligature; otherwise "ae", "oe" ("praedae", "coeli").
- Line breaks as "\n"; keep end-of-line hyphens exactly as printed ("sen-\ntentiam"). Do not join words.
- Italics: <i>…</i>. Capitals and small capitals: as capital letters, no markup ("PROLEGOMENA, IN QUIBUS REGULAE IX ET LEGES XIII."). Letter-spaced words without the spaces ("C A P U T II." → "CAPUT II.").
- Footnote calls: write [^n] at the place of the superior figure in the text, n as printed ("repugnet[^1], eamdem"). A call set after punctuation stays after it ("ab ipsis[^3]." or "edictum.[^3]" as printed).
- Greek as printed, with accents and breathings as far as you can read them; Hebrew as printed or [Hebrew].
- Illegible or damaged: [?] for one uncertain character, [...] for lost words, [word?] for a guess. In Greek, [?] for each letter you cannot read.

## Zones
- head: the running head without the page number ("DE JURE PRAEDAE. CAP. VII.", "DOCUMENTA.", "PRAEFATIO."), or "".
- page: the printed page number as a string ("77", "XII"), or "".
- body: the text, with marker lines (each on its own line):
  - "<<CAP n>>" before a chapter heading ("CAPUT VII." → <<CAP 7>>; "CAPUT PRIMUM." → <<CAP 1>>); keep the heading line as printed. On scan 25 put the work's title lines ("HUGONIS GROTII LIBER DE JURE PRAEDAE.") after "<<TITULUS>>", before <<CAP 1>>.
  - "<<H>>" before each other heading line set apart from the text (centred, capitals or small capitals): the chapter title, "QUAESTIO VI.", "ART. I. ...", "PARS I. ...", the headings of the Documenta. One <<H>> per printed heading line or per block of lines that forms one heading.
  - "<<P>>" before each new paragraph (an indented first line) that does not follow a heading directly. The first paragraph after a heading also gets <<P>>.
  - "<<CORRIGENDA>>" before the list of corrections on scan 20; "<<DOCUMENTA>>" before the title "DOCUMENTA." on scan 367.
- margin: the side notes, in order from the top: {"line": k, "text": "..."}, k = the number of the body line (counting the lines of body from 1, marker lines included) beside which the note stands. Write the note without the italic tags ("Regula I.", "Anno 1581.", "Artic. II.").
- notes: the footnotes in order: {"mark": "1", "text": "..."}, the text without the figure, Hamaker's brackets kept, italics as <i>…</i>, line breaks of the note not kept (join the note's lines with a space, keep line-end hyphens as "-" joined: "Ni-\ncom." → "Nicom."). If the foot of the page opens with a note continued from the previous page (no figure), give it as {"mark": "cont", "text": "..."}. A page without notes: [].
- kind: "praefatio", "text", "documenta", "blank", "other".
- notes_scan: anything odd (faint letters, a speck over a word, a call figure you cannot read, a call without a note or a note without a call, words read from context), briefly.

## Output
Write each page to `/home/user/NaturalLawEditions/work/tr/HAM68/s<NNNN>.json` as UTF-8 JSON:
{"vol":"HAM68","scan":101,"kind":"text","page":"77","head":"DE JURE PRAEDAE. CAP. VII.","body":"justitiam quae in commutatione est, inter partes, quae in\n...","margin":[],"notes":[{"mark":"1","text":"Summ. Ang. in v. Bellum. n. 8."}],"notes_scan":""}
Do every scan your task lists, in order. Write each page as soon as it is done; do not re-read your files. When all are written, reply with ONE line only: "HAM68 <first>-<last>: <n> files; pages <first printed>–<last printed>; markers <the <<CAP n>> markers you wrote>; problems: <none, or scans and what>".
