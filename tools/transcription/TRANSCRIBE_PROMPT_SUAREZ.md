# Transcription instructions (Suárez: *De legibus*, Coimbra 1612, LEG12; *Defensio fidei*, Coimbra 1613, DFI13; *De triplici virtute theologica*, Lyon 1621, TRV21)

You are transcribing scanned pages of three Latin folios by Francisco Suárez (Boston College copies, archive.org). Read the images of each page with the Read tool and write one JSON file per page with the Write tool. Work only from the images. Never paraphrase, modernize or complete text from memory, even when you know the work.

## The books
- LEG12: *Tractatus de legibus, ac Deo legislatore* (Coimbra: Diego Gomez de Loureyro, 1612). Title page; dedication "ILLVSTRISSIMO, AC REVERENDISSIMO D. D. Alphonso Furtado à Mendoça ..." (one column); "PROOEMIVM" (one column, folios 1–5); then Books I, II, III, VI and VII in two columns. A book opens "LIBER PRIMVS / DE LEGE IN COMMVNI, ..." with a short introduction; a chapter opens "CAPVT II." (letter-spaced, or "CAPVT PRIMVM.") and its title in italic.
- DFI13: *Defensio fidei catholicae* (Coimbra 1613). Title page; dedication "SERENISSIMIS REGIBVS, AC PRINCIPIBVS ..." (one column); chapters of Books III and VI in two columns, opening "CAPVT V." and an italic title.
- TRV21: *Opus de triplici virtute theologica* (Lyon 1621). Engraved title page; dedication "ILLVSTRISSIMO DOMINO, D. IOANNI EMMANVELI ..." and "E COLLEGIO CONIMBRICENSI ... BALTHASAR ALVARVS ... Ad Lectores pro Authore." (one column); "BENEVOLO LECTORI" (one column); disputations in two columns: "DISPVTATIO XVIII." and its title, then sections "SECTIO PRIMA." with an italic title. Small type, about 64 lines a column.
- Paragraphs are numbered in the outer margin ("7.", "8."), beside the line where the paragraph begins. The margins also carry italic summaries ("Alia significatio nominis, Ius.") and the names of authorities ("Cicero.", "D.Thom.", "Couarr.").
- In the gutter between the columns stand the letters A, B, C, D (and sometimes E): they are place marks of the print. Leave them out.

## Images
- A page in two columns has four images in `/home/user/NaturalLawEditions/work/scans/img/<VOL>/`: `p<NNNN>_a.jpg` the left column, top half; `_b.jpg` the left column, bottom half; `_c.jpg` the right column, top half; `_d.jpg` the right column, bottom half (NNNN = scan number, 4 digits). Each image keeps the column's outer margin with its side notes. Read all four, once each.
- A page in one column (title pages, dedications, the Prooemium, "Benevolo lectori") has two images: `_a.jpg` the top half and `_b.jpg` the bottom half, full width.
- The running head runs across the top of a and c: join the two parts ("Cap. 2. Quid ius significet, & quomodo ad legē comparetur.").
- At each cut a sliver of the line beyond may show at the edge (the bottom of a or c, the top of b or d). A line belongs to the image where it stands whole. Do not write it twice and do not leave it out.
- Ignore show-through, stamps, handwriting and specks.

## Diplomatic rules
- Keep original spelling, accents (à, è, ò, quàm, verò, ità), capitalization and punctuation exactly. Keep u and v, i and j as printed ("vt", "vnde", "iuris", "eius").
- Spacing: the print often sets no space after a comma, colon or point and a loose space before one. Write no space before , . ; : and one space after any of them where a word follows ("ne, ſeu", "rantia. Et", "dematur, etiam"). Keep the space before ? and ! as printed.
- Long s: write ſ wherever the print has a long s ("eſt", "ipſe", "neceſſarium"). Round s stays s.
- Abbreviations as printed, with these signs:
  - a tilde or bar over a letter for m or n: the letter with a combining tilde ("legẽ", "Nã", "quã", "dictũ", "nõ", "cõmunis");
  - "q;" for -que ("neq;", "atq;", "vtrumq;"); "&" as printed; "ę" for the e with a hook (e caudata, "quędam");
  - ꝑ (per), ꝓ (pro), ꝙ (quod) and "q̃" where the print uses those signs; "9" set high for -us: "ꝰ" ("quib9" → "quibꝰ").
  - æ and œ as printed; ct, st and other ligatures as plain letters.
- Line breaks as "\n"; keep end-of-line hyphens exactly as printed ("ſigni-\nficare"). The print often omits the hyphen at a line end: do not add one. Do not join words.
- Italics: <i>…</i>. Small capitals and capitals as capital letters; letter-spaced words written without the spaces ("C A P V T" → "CAPVT"). A large decorated initial is written as a normal capital joined to its word ("NVLLI mirum").
- Greek and Hebrew as printed, if any.
- Illegible or damaged: [?] for one uncertain character, [...] for lost words, [word?] for a guess.

## Zones
- head: the running head verbatim, both parts joined, without the page number ("Lib. 1. De natura legis in communi.", "Diſp. XIII. De bello."). A page with no head: "".
- page: the printed page or folio number as a string ("12"; "1" for "Fol. 1"), or "".
- body: the text: the left column (a, then b), then the right column (c, then d). Marker lines, each on its own line:
  - "<<TITULUS>>" before the lines of a title page (every line as printed, the imprint included).
  - "<<DEDICATIO>>" before the first line of a dedication; "<<PRAEFATIO>>" before the heading of a preface to the reader ("E COLLEGIO CONIMBRICENSI", "BENEVOLO LECTORI"); "<<PROOEMIUM>>" before "PROOEMIVM."
  - "<<LIBER n>>" before the heading lines of a book ("LIBER PRIMVS", "LIBER II."); n in Arabic figures.
  - "<<CAP n>>" before a chapter heading ("CAPVT II." and the title lines that follow it); n in Arabic figures.
  - "<<DISP n>>" before a disputation heading ("DISPVTATIO XVIII." and its title); "<<SECT n>>" before a section heading ("SECTIO PRIMA." and its title); n in Arabic figures; "SECTIO VLTIMA." is <<SECT ultima>>.
  - "<<§ n>>" before the body line beside which the margin prints the paragraph number n. Do not repeat the number in the margin list.
  - "<<P>>" before a new paragraph that has no number (an indented line).
  - "<<H>>" before any other heading line (a half-title over the Prooemium, "AD LECTOREM", a heading inside a dedication).
  - "<<FINIS>>" before "FINIS LIBRI ..." or "LAVS DEO." and the like.
  - Keep the heading lines as printed after their marker ("<<CAP 2>>\nCAPVT II.\n<i>Quid ius ſignificet, & quomodo ad legem comparetur.</i>").
- margin: the side notes other than paragraph numbers, in order (left column's notes, then the right column's), as {"line": k, "text": "..."}: k = the number of the body line (counting all body lines from 1, marker lines included) beside which the note begins. Write the note's lines joined with a space, keep its hyphens joined ("Alia ſigni-\nficatio" → "Alia ſignificatio"), no italic tags.
- catch: the catchword at the foot of the right column, or "". sig: the signature ("A 3", "Aa 2"), or "".
- kind: "title", "dedication", "preface", "text", "blank", "other".
- notes_scan: anything odd (faint, a stain over words, words read from context, a misprinted page number, a paragraph number out of sequence, a line you could not place), briefly.

## Output
Write each page to `/home/user/NaturalLawEditions/work/tr/<VOL>/s<NNNN>.json` as UTF-8 JSON:
{"vol":"LEG12","scan":25,"kind":"text","page":"12","head":"Lib. 1. De natura legis in communi.","body":"ius legem ſignificare: nam lex in iuſſio-\n...","margin":[{"line":2,"text":"Alia ſignificatio nominis, Ius."}],"catch":"refert","sig":"","notes_scan":""}
Do every scan your task lists, in order. Write each page as soon as it is done; do not re-read your files. When all are written, reply with ONE line only: "<VOL> <first>-<last>: <n> files; pages <first printed>–<last printed>; markers <the <<...>> markers other than § and P, in order>; § <first>–<last> per chapter or section; problems: <none, or scans and what>".
