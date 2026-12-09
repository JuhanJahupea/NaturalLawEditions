# Transcription instructions (Heineccius, *Elementa iuris naturae et gentium*, Halle 1738; siglum HEI38)

You are transcribing scanned pages of an 18th-century Latin book: Johann Gottlieb Heineccius, *Elementa iuris naturae et gentium, commoda auditoribus methodo adornata* (Halle, Orphanotropheum, 1738), the Naples copy (Google Books QeiUgZDCT_4C, archive.org bub_gb_QeiUgZDCT_4C), used for pages 190 and 191, which the Getty copy lacks. Octavo pages of about 22 lines of large type, with summaries in the outer margin and notes in small type. Read each page image with the Read tool and write one JSON file per page with the Write tool. Work only from the image. Never paraphrase, modernize or complete text from memory, even when you know the work.

## The book
- Front: title page; dedication "SERENISSIMO CELSISSIMOQVE PRINCIPI ... FRIDERICO" (paragraphs, signed at Halle 1737); preface "CANDIDO LECTORI S. P. D. IO. GOTTL. HEINECCIVS." (pages numbered II–XVI); "ELENCHVS CAPITVM".
- Two books ("LIB. I. IVS NATVRAE.", "LIB. II. IVS GENTIVM."), chapters ("CAP. I." and a title in capitals). The §§ are numbered in Roman numerals through each book, on a line of their own: "§. XXXI.".
- In the text, an asterisk "*)" points to a note; numbers such as "8)", "11)" number the propositions of a chapter. Keep both as printed.
- Notes: after the § they belong to, in smaller type, each opening with its mark "*)" (sometimes "**)"). Quotations in the notes are in italics; Greek is common. A note often runs over to the next page, where it continues without a mark at the top.

## Images
- Page image: `/home/user/NaturalLawEditions/work/scans/img/HEI38N/p<NNNN>.jpg` (NNNN = scan number, 4 digits), trimmed to the printed area. Read it once.
- Ignore library stamps, handwriting, show-through and specks; mention odd ones in notes_scan.
- Where letters are lost in the gutter or at a cropped edge, write the letters you see and [?] for each lost letter; give a guess as [word?]. Note the lines in notes_scan.

## Diplomatic rules
- Keep original spelling (vt, ciuilis, iuſtitia, adquirere), accents, capitalization and punctuation exactly, including spaces before ; : ? !. Do not keep an irregular space before a comma.
- Long s: write ſ wherever the print has a long s ("eſt", "ipſe", "neceſſarium"). Round s stays s.
- "&" and "et" as printed; æ and œ as printed; ct, st and other ligatures as plain letters. V for U in capitals as printed ("CAPVT", "IVRIS").
- Line breaks as "\n"; keep end-of-line hyphens exactly as printed ("obliga-\ntio"). Do not join words.
- Italics: <i>…</i>. Small capitals and capitals: as capital letters, no markup ("INTELLECTVS eſt facultas"). A large decorated initial is written as a normal capital joined to its word ("QVemadmodum").
- Greek as printed, with accents and breathings as far as you can read them; ligatures and abbreviations as plain letters ("καὶ", "τοῦ"): the στ ligature, which looks like ς or ϛ, is "στ" ("ἐστὶ", "ἀποστραφῆναι"); the ου ligature (ȣ, like an 8) is "ου". Hebrew: as printed, or [Hebrew] if you cannot read it.
- Illegible or damaged: [?] for one uncertain character, [...] for lost words, [word?] for a guess. In Greek, [?] for each letter you cannot read.

## Zones
- head: running head line verbatim, without the page number ("IVR. NAT. ET GENT. LIB. I.", "CAP. II. DE ACTION. HVMAN. NAT. ATQ. IND.", "PRAEFATIO."). A page without a head: "".
- page: printed page number as a string ("24", "XII"), or "".
- body: the text, with marker lines (each on its own line):
  - "<<DEDICATIO>>" before the dedication's heading; "<<PRAEFATIO>>" before the preface's heading; "<<ELENCHUS>>" before "ELENCHVS CAPITVM".
  - "<<P>>" before each new paragraph of the dedication and the preface (an indented first line).
  - "<<LIBER n>>" before a book heading (keep the heading lines as printed, with the title lines "ELEMENTA / IVRIS NATVRAE ET GENTIVM." above it on the first page).
  - "<<CAPUT n>>" before a chapter heading (CAP. XII. → <<CAPUT 12>>); keep the heading and the chapter title as printed.
  - "<<§ n>>" before the line that numbers a §, n in Arabic figures ("§. XXXI." → <<§ 31>>). Keep the printed line after the marker ("<<§ 31>>\n§. XXXI."). If the printed number is out of sequence, still write the printed number and say so in notes_scan.
  - "<<NOTA>>" before each note, the "*)" included; and before the continuation of a note at the top of a page (small type, no mark).
- margin: the marginal summaries, in order from the top: {"line": k, "text": "..."}, k = the number of the body line (counting the lines of body from 1, marker lines included) beside which the summary's first line stands. Keep its own line breaks as "\n".
- catch: the catchword under the last line, or "". sig: the signature at the foot ("A", "B 5"), or "".
- kind: "title", "dedication", "preface", "contents", "text", "blank", "other".
- notes_scan: anything odd (faint, gutter loss, cropped edge, words read from context, a misprinted § number), briefly.

## Output
Write each page to `/home/user/NaturalLawEditions/work/tr/HEI38N/s<NNNN>.json` as UTF-8 JSON:
{"vol":"HEI38N","scan":61,"kind":"text","page":"25","head":"CAP. II. DE ACTION. HVMAN. NAT. ATQ. IND.","body":"...","margin":[{"line":10,"text":"Inde\nconſci-\nentia."}],"catch":"ipſam","sig":"B 5","notes_scan":""}
Do every scan your task lists, in order. Write each page as soon as it is done; do not re-read your files. When all are written, reply with ONE line only: "HEI38N <first>-<last>: <n> files; pages <first printed>–<last printed>; markers <the <<...>> markers you wrote, in order, § markers as ranges per chapter>; problems: <none, or scans and what>".
