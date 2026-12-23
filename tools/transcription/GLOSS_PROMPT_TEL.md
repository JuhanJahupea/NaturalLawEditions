# English translations of the Latin and Greek in George Turnbull, *Education for Life* (ed. M. A. Stewart and Paul Wood, 2014)

Turnbull writes in English. The eight texts of this book are his letters (1718 to 1741), the manuscript essay "The Religion of the State" (c. 1723), the Philosophical Enquiry on the miracles of Christ (1739), Christianity neither False nor Useless (1732), the Impartial Enquiry into the Moral Character of Jesus Christ (1740), his dedication and preface to Three Dissertations (1740), his preface to the Justin (1746) and parts of A Treatise on Ancient Painting (1740). His notes quote Cicero, Horace, Persius, Pliny, Plutarch, Longinus and Plato at length, in Latin, and sometimes in Greek; a few Latin phrases and the mottoes of the title pages stand in the text. The reader of the edition may read neither language. You give each passage a plain English translation.

## Input (plain text, path given)

RUN blocks, each with: its id, the unit, whether it stands in the text, a note or a side-note, and its language; BEFORE: the text before it; LATIN or GREEK: the passage; AFTER: the text after it.

## Each translation

- Translate the passage as it stands into plain, accurate English. A run may be part of a longer quotation cut at a comma, a semicolon or a quotation mark: translate the run, using BEFORE and AFTER for the sense, and do not translate text outside it.
- A long run may join several extracts of one work, divided by "———": translate them in order and keep the divisions as "…".
- A Latin run may hold a few Greek words, and one run holds a short English aside ("(says Cicero)"): translate the Greek, keep the aside.
- Verse is run on in the text: translate it as prose.
- Words are sometimes run together where the transcription lost a line break (recessusMentis, curesHunc, PhraatesCaesaris, rationeillas): read them as two words.
- Greek is printed with accents, sometimes misprinted (ὰνἁςαςις for ἀνάστασις): read it as the Greek it stands for and translate it.
- A run that is not Latin or Greek (an English phrase, a name, a book title or a reference used as a title only): give `"skip": true` and no translation.
- `source`: only where the BEFORE or AFTER text names the author or work (e.g. "Cicero, De officiis I.4"); otherwise leave it out. Do not guess.
- `note`: a doubtful reading, briefly.

## How to work

Your message lists the batches: for each, an input file `<dir>/in/gNNN.txt` and an output file `<dir>/out/gNNN.json`. For each batch: read the input file with the Read tool (in parts with offset and limit if it is long), translate every run, and write the output file once with the Write tool. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote.

Output per batch: `{"glosses": [{"id", "translation", "source", "note", "skip"}]}`, one per run, `id` copied exactly; `source`, `note` and `skip` only where needed. When all batches are done, reply with one line per batch: runs, translated, skipped.
