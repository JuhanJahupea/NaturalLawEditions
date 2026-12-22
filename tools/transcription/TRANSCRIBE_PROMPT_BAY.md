# Transcription instructions (Bayle, *Commentaire philosophique*, 1686–1688: BAY86A, BAY86B, BAY87, BAY88)

You are transcribing scanned pages of a French book of 1686–1688: Pierre Bayle, *Commentaire philosophique sur ces paroles de Jésus-Christ, Contrain-les d'entrer* (Toronto copies, archive.org). Small pages (duodecimo) in one column of about 26 lines, roman and italic type. Read the image of each page with the Read tool and write one JSON file per page with the Write tool. Work only from the image. Never paraphrase, modernize or complete text from memory, even when you know the work.

## The volumes
- BAY86A, tome I (1686). Scan 3: title page. Then "LE LIBRAIRE AU LECTEUR." (2 pages); the "DISCOURS Préliminaire" (running head "PREFACE.", roman page numbers i–lxx); "TABLE DES MATIERES" (running head "TABLE."); then Part I: "COMMENTAIRE PHILOSOPHIQUE Sur ces paroles de l'Evangile selon S. Luc ..." and "PREMIERE PARTIE", chapters I–X, pages (1)–(192).
- BAY86B, tome II (1686). Scan 7: title page. Then Part II, "SECONDE PARTIE", chapters I–XI, pages (193)–(584).
- BAY87, Part III (1687). Scan 7: title page. "LETTRE DE L'AUTEUR A SON LIBRAIRE"; "PREFACE."; the commentary on Augustine's letters: forty extracts, each headed by a roman numeral ("V.") and "PAROLES DE S. AUGUSTIN." in small capitals, the extract in smaller type, then "REPONSE." and Bayle's answer; at the end "TABLE DES MATIERES".
- BAY88, *Suplément* (1688). Scan 5: title page. "PREFACE"; "TABLE DES CHAPITRES ET DES ARTICLES"; chapters "CHAPITRE I." … XXXI with titles; at the end "Fautes à corriger" (errata).
- Ignore library stamps, accession numbers, handwriting, specks and the faint show-through of the other side of the leaf. A blank page: kind "blank", body "".

## Diplomatic rules
- Keep original spelling, accents and their absence ("cét", "éxact", "pére", "aprés", "jusques"), capitalization and punctuation exactly, including the spaces the print sets before ; : ? ! and after (. Write the apostrophe as '.
- Long s: write ſ wherever the print has a long s, in roman and in italic ("eſt", "auſſi", "Proteſtans"). Round s stays s.
- "&" as printed (the italic ampersand too); æ and œ as printed; ct, st, ſſ and other ligatures as plain letters.
- Line breaks as "\n"; keep end-of-line hyphens exactly as printed ("plu-\nſieurs"). The print sets the hyphen as "-" or "=": write "-". Do not join words.
- Italics: <i>…</i>, opened and closed on each line. Look at each line: a page can switch between roman and italic in mid-line. Small capitals and capitals as capital letters; letter-spaced words without the spaces ("C H A P." → "CHAP."). A large initial is a normal capital joined to its word ("CEt Ouvrage").
- Latin, Greek and Hebrew as printed.
- Note calls: the print sets a small raised figure or letter before or after a word, with the note at the foot of the page ("¹ S. Auguſtin"). Write [^n] at its place, n as printed ("[^1]S. Auguſtin"); an asterisk is [^*].
- Illegible or damaged: [?] for one uncertain character, [...] for lost words, [word?] for a guess. In a tight gutter the first or last letters of a line may be hidden: write the letters you see and "[?]" once where letters are lost; do not complete the word from context; write "gutter" in notes_scan.

## Zones
- head: the running head verbatim, without the page number ("PREFACE.", "1. Ch.", "TABLE."). A page with no head: "".
- page: the printed page number as a string, without parentheses ("29", "xxix"), or "".
- body: the text, with marker lines, each on its own line:
  - "<<TITULUS>>" before the lines of a title page (every line as printed, the imprint included).
  - "<<LIBRAIRE>>" before "LE LIBRAIRE AU LECTEUR." (BAY86A).
  - "<<DISCOURS>>" before the heading of the Discours préliminaire (BAY86A).
  - "<<LETTRE>>" before "LETTRE DE L'AUTEUR A SON LIBRAIRE" (BAY87).
  - "<<PREFACE>>" before the heading "PREFACE" of BAY87 and BAY88.
  - "<<TABLE>>" before the heading of a table ("TABLE DES MATIERES", "TABLE DES CHAPITRES ET DES ARTICLES"). In a table, one line per printed line, the page number kept where it stands ("Abſurdité de la comparaiſon ... 26"); its sub-headings ("Pour la I. Partie du Commentaire", "CHAP. VI.", "V. Paroles de S. Auguſtin.", "REPONSE.") each after "<<H>>".
  - "<<PARTIE>>" before the heading of a part or of the commentary ("COMMENTAIRE PHILOSOPHIQUE Sur ces paroles ...", "SECONDE PARTIE. Contenant la réponſe ...", "Suplément du COMMENTAIRE ...").
  - "<<CHAP n>>" before a chapter heading ("Chapitre I." or "CHAP. I." and the title lines that follow); n in Arabic figures.
  - "<<AUG n>>" before the heading of an extract of Augustine in BAY87 (the numeral line and "PAROLES DE S. AUGUSTIN." and any reference line); n in Arabic figures.
  - "<<REPONSE>>" before "REPONSE." in BAY87.
  - "<<ERRATA>>" before "Fautes à corriger" (BAY88).
  - "<<P>>" before a new paragraph (an indented first line).
  - "<<H>>" before any other heading line (a centred title, a numbered article of the Supplément, "FIN").
  - Keep the heading lines as printed after their marker ("<<CHAP 6>>\nCHAP. VI.\nComparaiſon des Juges qui ſe trompent ...").
- notes: the footnotes in order: {"mark": "1", "text": "..."}, the text without the figure, italics as <i>…</i>; join a note's lines with a space, a line-end hyphen joining the word. A note continued from the page before: mark "cont". A page without notes: [].
- margin: side notes, if any, in order, as {"line": k, "text": "..."}: k = the number of the body line (counting all body lines from 1, marker lines included) beside which the note begins. Usually [].
- catch: the catchword at the foot of the page (the first word of the next page, set alone at the right under the last line), or "". It goes in catch only, never as a body line. sig: the signature ("A 4", "B 3", "** 3"), or "".
- kind: "title", "preface" (the publisher's note, the letter, the prefaces, the Discours préliminaire), "table", "text", "errata", "blank", "other".
- notes_scan: anything odd (faint, a stain over words, a tight gutter, words read from context, a misprinted page number, a line you could not place), briefly.

## Output
Write each page to `/home/user/NaturalLawEditions/work/tr/<VOL>/s<NNNN>.json` as UTF-8 JSON. The image of scan NNNN (4 digits) is `/home/user/NaturalLawEditions/work/scans/img/<VOL>/p<NNNN>.jpg`.
{"vol":"BAY86A","scan":104,"kind":"text","page":"2","head":"1. Ch.","body":"qui ſuit, en faiſant voir la force des\ntermes de l'original, & les divers ſens\n...","notes":[{"mark":"1","text":"au 3. l. de la doctr. Chrét."}],"margin":[],"catch":"pour","sig":"","notes_scan":""}
Do every scan your task lists, in order. If a file for a scan already exists, skip that scan. Write each page as soon as it is done; do not re-read your files. When all are written, reply with ONE line only: "<VOL> <first>-<last>: <n> files; pages <first printed>–<last printed>; markers <the <<...>> markers other than P, in order>; problems: <none, or scans and what>".
