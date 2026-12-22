# Transcription instructions (Bellarmine: *De laicis*, Paris 1620, LAI20; *Tractatus de potestate summi pontificis*, Rome 1610, POT10)

You are transcribing scanned pages of two Latin books by Robert Bellarmine (Rome, Biblioteca Nazionale Centrale copies, Google scans on archive.org). Read the images of each page with the Read tool and write one JSON file per page with the Write tool. Work only from the images. Never paraphrase, modernize or complete text from memory, even when you know the work.

## The books
- LAI20: *Disputationum Roberti Bellarmini ... de controversiis christianae fidei, tomus secundus* (Paris: Pierre Billaine, 1620), the book "LIBER TERTIVS, DE LAICIS SIVE SECVLARIBVS." (scans 270–295). A folio in two columns, numbered by column (505–556), small type, about 70 lines a column. The running head spans both columns: "Cap. XI. De Laicis. Lib. III. Cap. XI." with a column number at each outer corner. Scan 270 opens with the book's heading over both columns, then "CAPVT PRIMVM." and its italic title. Scan 270 may also show the last lines of the book before ("De Monachis"): leave them out. A chapter opens "CAPVT II." (letter-spaced, or "CAPVT PRIMVM.") and an italic title. Enumerations open with small capitals ("PRIMO", "SECVNDO", "RESPONDEO").
- POT10: *Tractatus de potestate summi pontificis in rebus temporalibus. Adversus Gulielmum Barclaium. Auctore Roberto S.R.E. Card. Bellarmino* (Rome: Bartholomaeus Zannettus, 1610). A quarto in one column, about 24 lines a page. Scan 3: title page. Scan 4: the leaf after it (the imprimatur, or blank). Scan 5 (p. 3): the half-title "DE POTESTATE SVMMI PONTIFICIS IN TEMPORALIBVS. ADVERSVS GVLIELMVM BARCLAIVM." and "PRAEFATIO." Then the testimonies of the writers of each nation, each opening with a centred italic heading ("Sententia illustrium Scriptorum nationis Italicae."), and the testimony of the councils. Then chapters "CAPVT I." with an italic title, to "CAPVT XLII." Scans 282–284: "INDEX CAPITVM HVIVS OPERIS." Running heads: "PRAEFATIO.", "SCRIPTORES ITALI", "Cap. III." and the like, with the page number at the outer corner. Paragraphs inside a chapter are often numbered at their start ("1 Primùm ex communi ...").
- In LAI20 the gutter between the columns carries the letters A, B, C, D, E: place marks of the print. Leave them out.
- Ignore the "Digitized by Google" mark, library stamps, handwriting, specks and the faint mirrored show-through of the other side of the leaf.

## Images
- LAI20: a page has four images in `/home/user/NaturalLawEditions/work/scans/img/LAI20/`: `p<NNNN>_a.jpg` the left column, top half; `_b.jpg` the left column, bottom half; `_c.jpg` the right column, top half; `_d.jpg` the right column, bottom half (NNNN = scan number, 4 digits). Read all four, once each. The book's heading on scan 270 runs across both columns at the top of a and c: write it once, before the left column.
- On some LAI20 pages the scan cuts off the outer edge of the page, with the last letters of the lines of the outer column. Write the letters you see, then "[?]" once where the line is cut ("ligno" cut after "lign" → "lign[?]"), whatever the number of letters lost. Do not complete the word from context. Write "edge cut" in notes_scan.
- At each cut a sliver of the line beyond may show at the edge (the bottom of a or c, the top of b or d). A line belongs to the image where it stands whole. Do not write it twice and do not leave it out.
- POT10: two images a page at full resolution, the upper part `/home/user/NaturalLawEditions/work/scans/img/POT10H/p<NNNN>_a.jpg` and the lower part `_b.jpg`. The parts overlap by a few lines: a line belongs to the image where it stands whole; do not write it twice. Small italic and the tilde and hook signs are easy to misread at a glance ("prælatio" is not "præſatio"; "alieniſſimus"): look at each word.

## Diplomatic rules
- Keep original spelling, accents (à, è, ò, quàm, verò, ità, planè), capitalization and punctuation exactly. Keep u and v, i and j as printed ("vt", "vnde", "iuris", "eius", "Barclaij").
- Spacing: write no space before , . ; : and one space after any of them where a word follows. Keep the space before ? and ! as printed.
- Long s: write ſ wherever the print has a long s ("eſt", "ipſe", "neceſſarium"). Round s stays s.
- Abbreviations as printed, with these signs:
  - a tilde or bar over a letter for m or n: the letter with a combining tilde ("legẽ", "quã", "dictũ", "nõ", "cõmunis");
  - "q;" for -que ("neq;", "atq;"); "q." where the print sets a point ("multiq."); "&" as printed; "ę" for the e with a hook ("quędam");
  - ꝑ (per), ꝓ (pro), ꝙ (quod) and "q̃" where the print uses those signs; "ꝰ" for the raised 9 of -us ("quibꝰ").
  - æ and œ as printed; ct, st and other ligatures as plain letters.
- Line breaks as "\n"; keep end-of-line hyphens exactly as printed ("ſigni-\nficare"). The print often omits the hyphen at a line end, or sets a small hook at the end of a short line to fill it out ("de_"): write neither. Do not join words.
- Italics: <i>…</i>. Small capitals and capitals as capital letters; letter-spaced words without the spaces ("C A P V T" → "CAPVT"). A large decorated initial is written as a normal capital joined to its word ("QVI librum", "DISSERVIMVS").
- Greek and Hebrew as printed, if any.
- Illegible or damaged: [?] for one uncertain character, [...] for lost words, [word?] for a guess.

## Zones
- head: the running head verbatim, without the page or column numbers ("Cap. XI. De Laicis. Lib. III. Cap. XI.", "SCRIPTORES ITALI", "Cap. III."). A page with no head: "".
- page: POT10: the printed page number as a string ("37"), or "". LAI20: the two column numbers joined by a hyphen ("511-512"), as printed.
- body: the text. LAI20: the left column (a, then b), then the right column (c, then d). Marker lines, each on its own line:
  - "<<TITULUS>>" before the lines of a title page (every line as printed, the imprint included).
  - "<<IMPRIMATUR>>" before a licence or imprimatur.
  - "<<LIBER>>" before the heading lines of the book of LAI20 ("LIBER TERTIVS, ...").
  - "<<HALFTITLE>>" before the half-title of POT10 on scan 5.
  - "<<PRAEFATIO>>" before "PRAEFATIO."
  - "<<SENT>>" before a heading of the testimonies ("Sententia illustrium Scriptorum nationis Gallicae.", "Sententia Conciliorum ...").
  - "<<CAP n>>" before a chapter heading ("CAPVT II." and the title lines that follow it); n in Arabic figures.
  - "<<P>>" before a new paragraph (an indented line, or a line that opens with a paragraph number or a small-capital word after a break).
  - "<<INDEX>>" before "INDEX CAPITVM ..."; in the index, one line per entry as printed.
  - "<<H>>" before any other heading line; "<<FINIS>>" before "FINIS" or "LAVS DEO" and the like.
  - Keep the heading lines as printed after their marker ("<<CAP 2>>\nCAPVT II.\n<i>Proponitur prima quæſtio; An politica poteſtas ſit bona, & Chriſtianis licita.</i>").
  - A paragraph number stays in the text as printed ("<<P>>\n1 Primùm ex communi").
- margin: side notes, if any, in order, as {"line": k, "text": "..."}: k = the number of the body line (counting all body lines from 1, marker lines included) beside which the note begins. Leave out the gutter letters of LAI20.
- catch: the catchword at the foot of the page (POT10) or of the right column (LAI20), or "". sig: the signature ("A 2", "R iij"), or "".
- kind: "title", "imprimatur", "preface", "text", "index", "blank", "other".
- notes_scan: anything odd (faint, a stain over words, words read from context, a misprinted page or column number, a line you could not place), briefly.

## Output
Write each page to `/home/user/NaturalLawEditions/work/tr/<VOL>/s<NNNN>.json` as UTF-8 JSON:
{"vol":"POT10","scan":40,"kind":"text","page":"37","head":"Cap. III.","body":"ſpiritualia de temporalibus diſponat. Quare non rectè\ncolligit Barclaius dum ſic ratiocinatur:\n<<P>>\nDiſſenſio eſt inter Theologos, & Canoniſtas, dum hi\n...","margin":[],"catch":"quod","sig":"C 3","notes_scan":""}
Do every scan your task lists, in order. Write each page as soon as it is done; do not re-read your files. When all are written, reply with ONE line only: "<VOL> <first>-<last>: <n> files; pages <first printed>–<last printed>; markers <the <<...>> markers other than P, in order>; problems: <none, or scans and what>".
