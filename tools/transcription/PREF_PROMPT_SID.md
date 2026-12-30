# Reading the title page and the preface of Sidney's *Discourses Concerning Government* (London 1698)

The edition's text is the 1698 print as the Text Creation Partnership keyed it (EEBO-TCP). The rest of the book was checked against a modern edition and a machine reading of the film; the title page and the preface (two pages, by the editor) have no modern witness, so you read them whole against the page images, word by word and letter by letter.

The input file gives the page images (each page in three overlapping thirds) and the keyed text: the title page (Tit) and the preface in units (Pref.1 to Pref.6). Italics are marked \*...\*, a new paragraph or line of the title page " / ", a page break [p. N].

Report every place where the keyed text differs from the print: a word, a letter, a capital, punctuation, italics, a paragraph break. Ignore: long s (the keyed text has s), the space the print sets before ; : ? !, line breaks, the hyphen of a word divided at the end of a line, and the type sizes of the title page. Do not correct the print: where the print has a misprint, the edition keeps it. The filmed copy may have corrections in ink: transcribe the printed letters, and say in `note` what the ink reads.

## How to work

Read the input file with the Read tool, then each image with the Read tool. Do not run scripts or shell commands and do not open other files. Write the output file once with the Write tool, as JSON:

`{"differences": [{"where": "Pref.3", "keyed": "the keyed words", "print": "the print's words", "sure": true, "note": ""}]}`

Give enough words in `keyed` that they occur once in that unit. If you find no difference, `differences` is empty. Reply with one line: the number of differences, how many sure.
