# Transcription instructions (Thomasius, six essays on church and state, 1697–1725; sigla HNR07, MIT05, KIR25, HAE97, MAG01, REL24)

You are transcribing scanned pages of six texts by Christian Thomasius. Four are German, set in Fraktur (black letter) with Latin and other foreign words in roman or italic type; two are Latin disputations in roman and italic type. Read each page image with the Read tool and write one JSON file per page with the Write tool. Work only from the image. Never paraphrase, modernize or complete text from memory, even when you know the work.

## The volumes
- HNR07: Thomasius's preface ("Vorrede") to the German Grotius, *Drey Bücher vom Rechte des Krieges und des Friedens* (Leipzig 1707), pages 1*–45* (scans 13–57). Scan 13 opens with the heading "Herrn Christian Thomasii … Vorrede Von der Historie des Rechts der Natur bis auf Grotium …" and the "Kurtzer Begriff der Vorrede": a list of 31 numbered heads (I.–XXXI.). Then the preface itself in paragraphs numbered with Roman figures ("III. Jedoch iſt …"), with side notes in the outer margin that repeat the heads. Running head "Thomasii Vorrede.". Page numbers with a star ("4 *"). This copy has a reader's underlining, strokes, figures and handwritten words in the margins: they are not part of the print. Leave them out; do not let the underlining hide letters (read through it).
- MIT05: "Abhandlung vom Recht Evangeliſcher Fürſten in Mittel-Dingen oder Kirchen-Ceremonien", no. II of Thomasius, *Auserlesene und in Deutsch noch nie gedruckte Schriften* (Halle 1705), scans 78–211 (a section title page, then pages 77–209). Scan 79 quotes church ordinances and the Augsburg Confession. The text is in chapters ("Das I. Hauptſtück. Von den Grundlehren …"), each with an "Inhalt." (a summary in one paragraph with §-numbers inside it) and then §§ ("§. I.", "§. II." …). The page number stands between ornaments at the top ("(79)"): no running head.
- KIR25: "III. Handel. Von der Macht der weltlichen Obrigkeit ihren Unterthanen ein fleiſſiges Kirchen-Gehen anzubefehlen", in *Gemiſchte Händel*, Dritter Theil (Halle 1725), pages 177–208 (scans 189–220). The first page (scan 189) begins with the end of the II. Handel; the last page (scan 220) ends with the beginning of the IV. Handel. On those two pages transcribe only the part of the III. Handel (see the markers) and say so in notes_scan. §§ "§. I." …; side notes; running heads such as "III. H. Befehl wegen" / "fleiſſigen Kirchen-Gehens.".
- HAE97: *Problema juridicum An hæreſis ſit crimen?* (Halle 1697), Latin, 48 scans: title page (scan 1), its verso (2), pages 1–42 (scans 3–44), and a letter of the praeses to the respondent, "Clariſſimo Domino RESPONDENTI … PRÆSES." (scans 45–48, no page numbers). The text is a dialogue between "Orthod." and "Chriſt." in sections numbered I., II. … (a centred Roman figure). After "Interim Vale!" on page 40 comes "SUMMARIA DISSERTATIONIS." (pages 40–42). The letter quotes Luther in German, set in Fraktur. Lettered footnotes ("(e) vid. præfat. …").
- MAG01: *Theſes inaugurales de crimine magiæ* (Halle 1701), Latin, 40 scans: title page (scan 1), its verso, "SUMMARIA" (from page 3), the theses in §§ ("§. I." …), and at the end a letter, "PRÆSES ad RESPONDENTEM SUUM." (pages 39–40, ending "FINIS."). Running heads "THESES INAUGURALES," / "DE CRIMINE MAGIÆ.".
- REL24: "I. Handel. Kurtze Lehr-Sätze Vom Recht eines Chriſtlichen Fürſten in Religions-Sachen", in *Gemiſchte Händel*, Zweyter Theil (Halle 1724), pages 1–43 (scans 21–63). A preface (side note "Vorrede.") and then 98 numbered theses ("I. Durch einen Fürſten …", up to "XCIIX."), with side notes and lettered footnotes ("t) Pufend. §. 42. …") that may run on to the next page. Running heads "I. H. Vom Recht eines Chriſtl." / "Fürſten in Religions-Sachen.".

## Images
- Page image: `/home/user/NaturalLawEditions/work/scans/img/<VOL>/p<NNNN>.jpg` (NNNN = scan number, 4 digits). Read it once.
- Ignore show-through (the faint mirrored text of the other side of the leaf), library stamps, shelfmarks, handwriting, underlining and specks. Mention odd things in notes_scan.

## Diplomatic rules
- Keep original spelling, capitalization, accents (quàm, à, verò) and punctuation exactly, including the spaces the print sets before ; : ? !. Do not keep an irregular space before a comma.
- Long s: write ſ wherever the print has a long s, in Fraktur and in roman type ("iſt", "deſſen", "eſt", "ipſe"). Round s stays s. ß as printed ("daß", "biß").
- Fraktur: write it in plain letters. Umlauts: ä ö ü, also where the print sets a small e over the vowel. Capital umlauts as printed ("Ae", "Ue", "Ä", "Ü"). The virgule "/" stays "/". The Fraktur abbreviation for "et cetera" (like "rc." or "zc."): write "ꝛc.". "J" for I and J as printed ("Jrrthum", "Jhr").
- Roman type inside Fraktur (Latin words, names, "materie", "Intention"): plain letters, no markup. Italic type: <i>…</i>, in German and in Latin pages.
- Latin: "&" as printed; æ and œ as printed; the sign for -que after q: "q;"; a tilde or bar over a vowel for m or n: the vowel with a combining tilde ("quã").
- Ligatures (ct, st, ch, ck, tz) as plain letters.
- Line breaks as "\n". Keep end-of-line hyphens as printed: the print uses "=" or a double stroke; write "-" ("Ge-\nwalt"). Do not join words. A hyphen inside a compound ("Lehr = Sätze", "Kirchen=Ordnung") is written "-" ("Lehr-Sätze").
- Capitals and small capitals as capital letters, no markup; letter-spaced words without the spaces. A large decorated initial is written as a normal capital joined to its word ("DEmnach", "ICh habe").
- Greek as printed, with accents and breathings as far as you can read them. Hebrew as printed, or [Hebrew].
- Illegible or damaged: [?] for one uncertain character, [...] for lost words, [word?] for a guess.

## Zones
- head: the running head without the page number ("Thomaſii Vorrede.", "III. H. Befehl wegen", "PROBLEMA JURIDICUM", "THESES INAUGURALES,"), or "".
- page: the printed page number as a string ("4*", "79", "177"), or "" where none is printed.
- body: the text, with marker lines (each on its own line):
  - "<<TITULUS>>" before the lines of a title page (HAE97 and MAG01 scan 1, MIT05 scan 78); keep every line as printed.
  - "<<UEBERSCHRIFT>>" before a heading that opens the text: HNR07 "Herrn Christian Thomaſii …"; KIR25 "III. Handel."; REL24 "I. Handel."; HAE97 the heading on page 1 ("PROBLEMA JURIDICUM AN HÆRESIS SIT CRIMEN?"). Keep the heading lines as printed.
  - "<<BEGRIFF>>" before "Kurtzer Begriff der Vorrede." (HNR07). The numbered heads of the list stay as printed, one after another, with their line breaks.
  - "<<VORREDE>>" before the first line of a preface that is not numbered: HNR07 the first line after the Kurtzer Begriff; REL24 the first line after the heading ("ICh habe in der Hiſtoria …").
  - "<<ZEUGNISSE>>" before the first line of the quotations on MIT05 scan 79.
  - "<<CAP n>>" before a chapter heading ("Das I. Hauptſtück." and its title lines); n in Arabic figures.
  - "<<INHALT>>" before "Inhalt." (MIT05).
  - "<<§ n>>" where a numbered section or paragraph begins: before "§. I." (MIT05, KIR25, MAG01), before a paragraph that opens with a Roman figure (HNR07 "III. Jedoch …", REL24 "LII. Der Zweck …"), before a centred section number (HAE97 "I."). Keep the printed number after the marker ("<<§ 3>>\nIII. Jedoch iſt …", "<<§ 1>>\n§. I."). n is the printed number in Arabic figures (IIX = 8, XCIIX = 98). If the printed number is out of sequence, still write the printed number and note it in notes_scan. Not in the Kurtzer Begriff, the Inhalt or the Summaria: there the numbers stay in the text with no marker.
  - "<<SUMMARIA>>" before "SUMMARIA DISSERTATIONIS." (HAE97) or "SUMMARIA." (MAG01).
  - "<<EPISTOLA>>" before the first line of a letter at the end (HAE97 "Clariſſimo Domino RESPONDENTI", MAG01 "PRÆSES ad RESPONDENTEM SUUM.").
  - "<<P>>" before a new paragraph that has no number (an indented line, a block quotation, a speaker in the dialogue does NOT get one: "Orthod." and "Chriſt." stay in the running text as printed).
  - "<<ENDE>>" after the last line of the III. Handel on KIR25 scan 220. Write nothing after it.
- margin: the side notes, as [{"line": n, "text": "..."}]: n = the 1-based body line (marker lines counted) beside which the note begins; text with its line breaks as "\n" and its hyphens as printed. Only printed notes: never handwriting. [] if none.
- notes: footnotes below the text, in order, as {"mark": "t)", "text": "..."}: mark as printed ("t)", "(e)", "*"); "+" for the continuation of a note from the previous page (small type at the top of the notes with no mark). text with "\n" line breaks. [] if none.
- catch: the catchword under the last line, or "". sig: the signature at the foot ("A 2", "M", "a"), with any bracketed volume note printed there ("(Gem. Hand. III. Th.) M"); or "".
- kind: "title", "blank", "text", "contents" (the Kurtzer Begriff, an Inhalt that fills the page, the Summaria), "letter", "other".
- notes_scan: anything odd (faint, cropped edge, gutter shadow, underlining or handwriting over words, words read from context, a page shared with another text), briefly.

## Output
Write each page to `/home/user/NaturalLawEditions/work/tr/<VOL>/s<NNNN>.json` as UTF-8 JSON:
{"vol":"REL24","scan":40,"kind":"text","page":"20","head":"I. H. Vom Recht eines Chriſtl.","body":"...","margin":[{"line":2,"text":"Der wah-\nren\nChriſtli-\nchen Re-\nligion\nZweck/ …"}],"notes":[{"mark":"+","text":"ob die Kirche …"},{"mark":"t)","text":"Pufend. §. 42. …"}],"catch":"auch","sig":"","notes_scan":""}
Do every scan your task lists, in order. Write each page as soon as it is done; do not re-read your files. When all are written, reply with ONE line only: "<VOL> <first>-<last>: <n> files; pages <first printed>–<last printed>; markers <the <<...>> markers you wrote, in order, § markers as ranges>; problems: <none, or scans and what>".
