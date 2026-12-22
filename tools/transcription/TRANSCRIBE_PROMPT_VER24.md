# Transcription instructions (Grotius, *De veritate religionis christianae*, ed. Le Clerc, The Hague 1724; siglum VER24)

You are transcribing scanned pages of an 18th-century Latin book: Hugo Grotius, *De veritate religionis christianae. Editio adcuratior, quam tertium recensuit, notulisque illustravit Joannes Clericus* (Hagae-Comitis: apud fratres Vaillant & Prevost, 1724), archive.org copy bub_gb_yT1XXJjh-24C (a Google scan of the Naples copy). Small pages of about 24 lines in large roman type, with notes in small type in two columns under the text. Read each page image with the Read tool and write one JSON file per page with the Write tool. Work only from the image. Never paraphrase, modernize or complete text from memory, even when you know the work.

## The book
- Scan 5: title page. Scans 7–9: Le Clerc's dedication "VERITATIS ET VIRTUTIS AMANTIBUS S. P. D. JOANNES CLERICUS." Scans 10–12: "LECTORI S. P. D. JOANNES CLERICUS." (mostly italic). Scan 13: Grotius's dedication "D. HIERONYMO BIGNONIO" (Paris, 27 August 1639). Scans 14–18: the Analysis (a list of the sections of each book with page numbers, in italic, in two columns).
- Scans 21–342: Books I–VI, pages 1–310. Running head "H. GROTIUS DE VERIT." on the left pages, "REL. CHRIST. LIB. I." on the right pages (capitals and small capitals), with the page number at the outer corner and, at the inner corner, the number of the current section ("§" on the left pages, "VII." on the right). A book opens with "HUGO GROTIUS DE VERITATE RELIGIONIS CHRISTIANÆ", then "LIBER PRIMUS." (SECUNDUS …). Sections open with a centred heading in italic: "§ I. <i>Occasio Operis.</i>".
- Scan 343: the printer's address, headed "TYPOGRAPUS LECTORI S." (page 311). Scans 344–349: "LOCA PRÆTERMISSA" (pages 312–317): long Greek passages of the notes, each opening with a page reference ("Pag. 33.").
- Scans 350–389: Le Clerc's book "JOANNIS CLERICI DE ELIGENDA, INTER DISSENTIENTES CHRISTIANOS, SENTENTIA LIBER." Scans 390–407: "JOANNIS CLERICI CONTRA INDIFFERENTIAM RELIGIONUM LIBER." Both are divided into sections "§ I." with italic headings, like Grotius's books. Scans 408–416: "TESTIMONIA DE HUGONIS GROTII AFFECTU ERGA ECCLESIAM ANGLICANAM": a short address to the reader, then three letters headed "I.", "II.", "III.".
- Ignore the "Digitized by Google" mark, library stamps, a reader's underlining and the faint mirrored show-through of the other side of the leaf.

## Images
- Each page comes as two images at full resolution: the upper part `/home/user/NaturalLawEditions/work/scans/img/VER24H/p<NNNN>_a.jpg` and the lower part `/home/user/NaturalLawEditions/work/scans/img/VER24H/p<NNNN>_b.jpg` (NNNN = scan number, 4 digits). The two parts overlap by about a tenth of the page: the last lines of _a are the first lines of _b. Write those lines once. Read each image once.
- Where letters are lost in a blot, a fold or the gutter, write the letters you see and [?] for each lost letter; give a guess as [word?]. Note it in notes_scan.

## Diplomatic rules
- Keep the spelling, accents (quàm, à, ità, planè, illâ), capitalization and punctuation as printed. Write no space before , . ; : ? ! (the print's thin spaces before punctuation are not kept).
- Long s: write ſ wherever the print has a long s ("eſt", "ipſe", "neceſſario"). Round s stays s.
- "j" and "v" as printed; æ and œ where the print sets them; "&" as printed; ct, st and other ligatures as plain letters.
- Line breaks as "\n"; keep end-of-line hyphens exactly as printed ("hu-\nmani"). Do not join words.
- Italics: <i>…</i>. Capitals and small capitals: as capital letters, no markup. Letter-spaced words without the spaces ("L I B E R" → "LIBER"). A large decorated initial is written as a normal capital joined to its word ("QUÆRERE").
- Note calls: the print sets a small superior figure before the word the note explains ("¹ Ræmundus Sebundus"). Write [^n] at its place, n as printed ("[^1]Ræmundus"). The notes under a page often belong to calls on an earlier page, and a call often has its note on a later page: write the calls and the notes each where they are printed. Write no call you cannot see; if a lemma's words stand on the page and no figure is visible, say so in notes_scan. An asterisk call is [^*].
- Greek as printed, with accents and breathings as far as you can read them; ligatures and abbreviations written out as plain letters ("καὶ", "γὰρ", "τῶν"). The notes and the Loca prætermissa use many Greek ligatures; read them letter by letter. Never supply Greek, Latin or Hebrew from your memory of the quoted author: write what the image shows, and [?] for each letter you cannot read. A quotation completed from memory is an error even when it is right. Hebrew: as printed, or [Hebrew] if you cannot read it.
- Illegible or damaged: [?] for one uncertain character, [...] for lost words, [word?] for a guess. In Greek, [?] for each letter you cannot read.

## Zones
- head: the running head without the page number and without the section number ("H. GROTIUS DE VERIT.", "REL. CHRIST. LIB. I.", "LOCA PRÆTERMISSA.", or as printed in Le Clerc's books), or "".
- page: the printed page number as a string ("10"), or "".
- sect: the section number printed at the inner corner of the running head, as printed ("§", "VII.", "IV. V."), or "".
- body: the text, with marker lines (each on its own line):
  - "<<TITULUS>>" before the title page; "<<DEDICATIO>>" before "VERITATIS ET VIRTUTIS AMANTIBUS"; "<<LECTORI>>" before Le Clerc's "LECTORI"; "<<BIGNONIO>>" before the dedication to Bignon; "<<ANALYSIS>>" before the first line of the Analysis; "<<TYPOGRAPHUS>>" before "TYPOGRAPUS LECTORI S."; "<<LOCA>>" before "LOCA PRÆTERMISSA"; "<<TESTIMONIA>>" before the heading of the testimonies.
  - "<<LIBER n>>" before the heading that opens a book of Grotius (n = 1 … 6), with the heading lines kept as printed after it ("HUGO GROTIUS\nDE\nVERITATE\nRELIGIONIS\nCHRISTIANÆ\n…\nLIBER PRIMUS."). "<<ELIGENDA>>" and "<<INDIFFERENTIA>>" before the headings of Le Clerc's two books.
  - "<<§ n>>" before a section heading, n in arabic figures ("<<§ 6>>\n§ VI. <i>Deum eſſe æternum, omnipotentem,\nomniſcientem, omnino bonum.</i>"). Keep the printed heading after the marker. If the printed number is plainly wrong, still write the printed number and note it in notes_scan.
  - In the testimonies, "<<T n>>" before each letter's heading ("I.", "II.", "III.").
  - In the Loca prætermissa, "<<PAG n>>" before each passage's page reference ("Pag. 33." → <<PAG 33>>).
  - "<<P>>" before each new paragraph (an indented first line) inside a section that does not follow a heading directly.
  - In the Analysis, the section numbers and page numbers stay as printed; no § markers. Read the left column, then the right.
- notes: the notes in the order they are printed, the left column first, then the right: {"mark": "1", "text": "..."}, the text without the figure, italics as <i>…</i>, the lemma and its "]" kept ("<i>De uſu partium</i>] Lib. III. c. 10. …"), "Clericus." at the end kept. Join the note's lines with a space; a line-end hyphen joins the word ("Scripto-\nres" → "Scriptores"). If a column opens with a note continued from the previous page or column (no figure), give it as {"mark": "cont", "text": "..."}. A page without notes: [].
- catch: the catchword under the last line of the text, or "". sig: the signature at the foot ("A", "A 2", "* 5"), or "".
- kind: "title", "preface" (the dedications and addresses), "contents" (Analysis), "text", "loca" (Loca prætermissa), "blank", "other".
- notes_scan: anything odd (faint letters, a blot over a word, a call figure you cannot read, a call without a note or a note without a call, words read from context), briefly.

## Output
Write each page to `/home/user/NaturalLawEditions/work/tr/VER24/s<NNNN>.json` as UTF-8 JSON:
{"vol":"VER24","scan":30,"kind":"text","page":"10","head":"H. GROTIUS DE VERIT.","sect":"§","body":"ſiſtit, tantum, nec plus ei communicavit;\n...","notes":[{"mark":"1","text":"<i>De uſu partium</i>] Lib. III. c. 10. qui locus lectu digniſſimus, … Clericus."}],"catch":"ſe.","sig":"","notes_scan":""}
Do every scan your task lists, in order. Write each page as soon as it is done; do not re-read your files. When all are written, reply with ONE line only: "VER24 <first>-<last>: <n> files; pages <first printed>–<last printed>; markers <the <<...>> markers you wrote, in order, § markers as ranges>; problems: <none, or scans and what>".
