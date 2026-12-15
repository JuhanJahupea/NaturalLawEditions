# Transcription instructions (Thomasius, *Institutiones jurisprudentiae divinae*, Frankfurt and Leipzig 1688; siglum THO88)

You are transcribing scanned pages of a 17th-century Latin book: *Christiani Thomasii Institutiones jurisprudentiae divinae, in positiones succinctè contractae* (Frankfurt and Leipzig: Moritz Georg Weidmann, 1688), the Bayerische Staatsbibliothek copy Ph.u. 503#Beibd.2 (MDZ bsb10047156), colour scans. Small octavo pages of about 26 lines. Read each page image with the Read tool and write one JSON file per page with the Write tool. Work only from the image. Never paraphrase, modernize or complete text from memory, even when you know the work.

## The book
- Front (scans 1–4): the title page; the dedication to Johann Friedrich von Rhez (two pages, "SERENISSIMI ET POTENTISSIMI PRINCIPIS ... DOMINO JOHANNI FRIDERICO DE RHEZ ... devotus Cliens Christianus Thomasius.").
- "DISSERTATIO Prooemialis ad Auditores." (pages 1–94): numbered §§ that open a paragraph with "§. 1." in the line itself ("§. 5. Poſtquam igitur …"). Running heads "DISSERTATIO" (even pages) and "PROŒMIALIS." (odd pages). Pages 72–80 or so quote Seckendorff and Luther in German, set in Fraktur (black letter) with Latin words in roman or italic type among them. The last §§ list corrections and misprints ("Irrepserunt etiam non pauca ſphalmata typographica …").
- Liber I (pages 3–152): it opens "INSTITUTIONUM JURISPRUDENTIÆ DIVINÆ Cap. I. De Jurisprudentiâ in genere." Five chapters. Each § begins with its number on a line of its own, centred ("§. 1."), and the text below. Running heads such as "CAP. I. DE JURISPRUD." / "IN GENERE.", "LIB. I. CAP. V. DE OFFICIIS" / "HOMINIS ERGA DEUM." It ends "FINIS LIBRI PRIMI."
- Liber II and Liber III: each has its own title page ("CHRISTIANI THOMASII Liber Secundus INSTITUTIONUM JURISPRUDENTIÆ DIVINÆ …" with a motto from Lactantius and the imprint), a blank verso, and a dedication of two pages (Liber II to Johann Friedrich Bachoff von Echt; Liber III to August Heiland). Then the text: the first page has "INSTITUTIONUM JURISPRUDENTIÆ DIVINÆ LIBRI SECUNDI CAP. I. De Officio hominis erga ſeipſum." Liber II has eleven chapters (pages 1–344), Liber III eleven (pages 1–378, some page numbers misprinted or repeated). A new chapter inside a book opens with a heading such as "CAPUT VI." and its title.
- No footnotes and no printed marginal notes are expected. Handwritten notes in the margins (a reader's references such as "ad c. 9. §. 21") are not part of the print: leave them out.

## Images
- Page image: `/home/user/NaturalLawEditions/work/scans/img/THO88/p<NNNN>.jpg` (NNNN = scan number, 4 digits). Read it once. Colour scan; show-through from the other side of the leaf and stains on many pages. Ignore show-through, library stamps, handwriting and specks.

## Diplomatic rules
- Keep original spelling, accents (quàm, à, ità, verò, hîc), capitalization and punctuation exactly, including the spaces the print sets before ; : ? !. Do not keep an irregular space before a comma.
- The print often writes "qv" for "qu" ("qvod", "neqve", "aliqvis") and sometimes "qu" on the same page. Copy each word as printed. "J" and "j" as printed ("Jus", "ejus").
- Long s: write ſ wherever the print has a long s ("eſt", "ipſe", "neceſſarium"). Round s stays s.
- The sign for -que after q: write "q;" ("neq;", "utrumq;"). A tilde or bar over a vowel standing for m or n: write the vowel with a combining tilde as printed ("quã", "doctrinã").
- "&" as printed; æ and œ as printed; ct, st and other ligatures as plain letters.
- Line breaks as "\n"; keep end-of-line hyphens exactly as printed ("obliga-\ntio"; the print often uses "=" or a double hyphen: write "-"). Do not join words.
- Italics: <i>…</i>. Small capitals and capitals: as capital letters, no markup; letter-spaced words written without the spaces ("G r o t i u s" → "GROTIUS", "Grotius" in small capitals after a capital → "GROTIUS"). A large decorated initial is written as a normal capital joined to its word ("MOris eſt").
- German in Fraktur: write it in plain letters, with ſ for the long s and the umlauts as ä ö ü; keep the virgule "/" as "/". Roman or italic Latin words inside the German: plain letters, italics as <i>…</i>.
- Greek as printed, with accents and breathings as far as you can read them. Hebrew: as printed, or [Hebrew].
- Illegible or damaged: [?] for one uncertain character, [...] for lost words, [word?] for a guess.

## Zones
- head: running head line verbatim, without the page number ("DISSERTATIO", "PROŒMIALIS.", "CAP. I. DE JURISPRUD.", "LIB. II. CAP. XI. DE INTERPRET."). A page with no head (a title page, a dedication, the first page of a book): "".
- page: printed page number as a string ("64"), or "" where none is printed. Write the number the page prints, even when it repeats or breaks the sequence, and note that in notes_scan.
- body: the text, with marker lines (each on its own line):
  - "<<TITULUS>>" before the lines of a title page (keep every line as printed, the motto and the imprint included).
  - "<<DEDICATIO>>" before the first line of a dedication (on its first page only).
  - "<<DISSERTATIO>>" before "DISSERTATIO Prooemialis ad Auditores."
  - "<<LIBER n>>" before the heading lines of the first page of a book ("INSTITUTIONUM JURISPRUDENTIÆ DIVINÆ" and, in Libri II and III, "LIBRI SECUNDI" / "LIBRI TERTII"); n = 1, 2, 3. Keep the heading lines as printed.
  - "<<CAP n>>" before a chapter heading ("Cap. I." or "CAPUT VI." and the title lines that follow it); n in Arabic figures. Keep the heading lines as printed.
  - "<<§ n>>" where a numbered § begins: before the line "§. 5." standing alone, or before the line that opens "§. 5. …" in the Dissertatio. Keep the printed text after the marker ("<<§ 5>>\n§. 5."). n is the printed number in Arabic figures. If the printed number is plainly wrong (out of sequence), still write the printed number and note it in notes_scan.
  - "<<P>>" before a new paragraph that is not a § (an indented line inside a §, a quotation set off as a block, a new paragraph of a dedication).
  - "<<FINIS>>" before "FINIS LIBRI PRIMI." and the like.
- margin: printed marginal notes, if any, as {"text": "..."}; usually []. notes: printed footnotes, if any, as {"mark": "*", "text": "..."}; usually [].
- catch: the catchword at the foot, after the last line, or "". The foot line often carries both the signature and the catchword ("A 2 §. 4."): the signature goes to sig, the rest to catch ("§. 4."). sig: the signature ("a 2", "A 3", "Aa 2", "Yyy 2"), or "".
- kind: "title", "dedication", "dissertatio", "text", "blank", "other".
- notes_scan: anything odd (faint, show-through, gutter shadow, a stain over words, words read from context, a repeated or wrong page number, a misprinted § number, Fraktur), briefly.

## Output
Write each page to `/home/user/NaturalLawEditions/work/tr/THO88/s<NNNN>.json` as UTF-8 JSON:
{"vol":"THO88","scan":99,"kind":"text","page":"3","head":"","body":"...","margin":[],"notes":[],"catch":"§. 4.","sig":"A 2","notes_scan":""}
Do every scan your task lists, in order. Write each page as soon as it is done; do not re-read your files. When all are written, reply with ONE line only: "THO88 <first>-<last>: <n> files; pages <first printed>–<last printed>; markers <the <<...>> markers you wrote, in order, § markers as ranges per chapter>; problems: <none, or scans and what>".
