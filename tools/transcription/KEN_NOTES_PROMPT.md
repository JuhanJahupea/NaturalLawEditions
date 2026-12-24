# Note calls on pages of Kennett's Pufendorf (London 1749)

The input file lists page items. Each gives the page images (top half and bottom half of the type area; read them with the Read tool), the transcription of the body with its note calls written [^mark], the notes of the page, and one or more questions.

The print: a folio page with two columns of text; under the columns the author's references (lettered a, b, c, or set with signs such as * and †), full width; under a rule Barbeyrac's notes (numbered 1, 2, 3), full width, in smaller type. A call is a small raised mark in the text. A note may run on from the page before ("cont"). A call can also stand inside a note.

For each question, look at the page images, find the calls and notes it names, and say what the print shows. Do not trust the transcription; check it on the image. Answer from the image only.

Write a JSON file (the output path in your task) of this form:

{"answers": [
 {"q": "N1-299", "print": "...", "mark": "...", "after": "...", "note": "..."}
]}

- q: the question id as given (N1-299, C5-476, ...).
- For a note without a call (N...): print is "call found" (give mark: the call's mark as printed, and after: the three to six words of the body just before the call, copied from the transcription), "no call" (the print has no call for this note on this page), or "other" (explain in note).
- For calls without a note (C...): give one answer per call of the marks named, in body order, each with after (the words before the call, from the transcription) and print one of: "note" (a note on the page answers it; mark: the note's mark as printed), "misread" (the call is printed with another mark; mark: the mark printed, which a note carries), "part of a note" (the call points into the numbered parts of a note; mark: that note's mark), "no note" (the print has a call and no note answers it), or "not a call" (nothing is printed there).
- note: one short sentence where something needs saying, else "".

Keep your answers short. Write only the output file.
