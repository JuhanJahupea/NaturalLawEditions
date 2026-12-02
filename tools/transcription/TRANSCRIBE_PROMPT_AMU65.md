# Transcription instructions (Vattel, *Dialogue entre le Prince de \*\*\*\*\*\*\* & son Confident*, in *Amusemens de littérature, de morale et de politique*, La Haye 1765)

You are transcribing scanned pages of an 18th-century French book: Emer de Vattel's *Dialogue entre le Prince de \*\*\*\*\*\*\* & son Confident, sur quelques parties essentielles de l'Administration publique*, printed in *Amusemens de littérature, de morale et de politique* (La Haye 1765, pp. 20–48; the sheets of the *Mélanges* of 1760; siglum AMU65). Small octavo pages. A dialogue: an italic opening paragraph, then speeches that open with the speaker's name (LE PRINCE., LE COMTE.). No numbered paragraphs. Footnotes at the foot, if any. Read each page image with the Read tool and write one JSON file per page. Work only from the image. Never paraphrase, modernize or complete text from memory, even when you know the work.

## Images and effort
- Page image: `<WORK>/scans/img/AMU65/p<NNNN>.jpg` (NNNN = PDF page, 4 digits), trimmed to the printed area. Read it once.
- If the footnotes are too small to read with confidence, crop them, at most two crops per page:
  `python3 -I <TOOLS>/crop2.py AMU65 <page> <x0> <y0> <x1> <y1>` with fractions (0–1) of the page image, e.g. `0 0.6 1 1`. It prints the crop's path; read that with the Read tool. Never crop the main text.
- Ignore the "Digitized by Google" mark, library stamps, handwriting and specks; mention odd ones in notes_scan. Ornaments and decorated initials: write the initial as a normal capital joined to its word ("LE jour").

## Diplomatic rules
- Keep original spelling, accents (or their absence), capitalization and punctuation exactly, including spaces before ; : ? ! and inside "( a )".
- Long s: write ſ wherever the print has a long s. Round s stays s.
- "&" as printed; æ / œ as printed; ct, st and other ligatures as plain letters.
- Quotation marks: keep „ or ,, at the start of a line exactly as printed. Asterisks that stand for names ("Prince de *******"): keep their number exactly.
- Line breaks as "\n"; keep end-of-line hyphens exactly as printed ("ob-\nligation"). Do not join words. A new speech starts a new line.
- Italics: <i>…</i>. Small capitals and capitals: as capital letters, no markup (LE COMTE., LE PRINCE., CICERON). A large initial letter is written as a normal capital joined to its word.
- Latin: as printed. Illegible or damaged: [?] for one uncertain character, [...] for lost words, [word?] for a guess.

## Zones
- head: running head line verbatim ("DIALOGUE", "SUR L'ADMINISTRAT. PUBLIQUE."), or "" on the first page. page: printed page number as string ("20" for "( 20 )"), or "".
- body: main text as printed, title included on the first page. Note calls exactly as printed: "*", "(a)", "(1)".
- notes: the footnotes in reading order. One entry per note: {"mark": "*", "text": "..."}. A note continued from the previous page (it starts mid-sentence): mark "cont".
- catch: catchword under the main text, or "". catch_notes: catchword under the notes, or "". sig: signature mark at the foot ("B", "B ij"), or "".
- kind: "text", "title", "blank", "other".
- notes_scan: anything odd (faint, broken type, show-through), briefly.

## Output
Write each page with the Write tool to `<WORK>/tr/AMU65/s<NNNN>.json` as UTF-8 JSON:
{"vol":"AMU65","scan":31,"kind":"text","page":"14","head":"...","body":"...","notes":[...],"catch":"...","catch_notes":"","sig":"","notes_scan":""}
Do every scan in your range. If a file for a scan already exists, skip that scan. Write each page as soon as it is done; do not re-read your files. When all are written, reply with ONE line only: "AMU65 <first>-<last>: <n> files; speeches <count>; problems: <none, or scans and what>".
