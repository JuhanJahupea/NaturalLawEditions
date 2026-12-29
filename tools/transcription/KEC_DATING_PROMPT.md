# Readings on page images: Kames, Elements of Criticism, Edinburgh 1765 and 1769

The batch file (JSON) is a list of items. Each item is a place where the first edition of the book (1762) and the sixth (1785)
differ. A script read the editions between in their OCR and decided which of the two readings each one prints. You check the
script on the page images.

Each item has:
- "1785 text": the words of 1785 at the place. Empty where 1785 has nothing there (1762 has words that 1785 dropped).
- "1762 text": the words of 1762 at the place. Empty where 1762 has nothing there (1785 added the words).
- "1785 text around" and "1762 keyed text around": each text with about ten words on each side, the place in [ ].
- "images": absolute paths to .jpg crops, one for each print named in "prints" (1765 or 1769), in the same order.

Open every image of an item with the Read tool before you answer it. The red frame marks the place: the words the print has
there, or, where the print has nothing between two words, those two words. The frame can be a word off: read the line and the
lines around it. Read only what the print shows. Do not correct it and do not guess from sense. The prints use long s (ſ), which
looks like f without the crossbar on the right. Write long s as s. Spelling of the time (chearful, compleat, shew'd) and stops do
not count: judge the words.

For each image, answer:
- "1785": the print reads as "1785 text" (where "1785 text" is empty: the print has nothing at the place).
- "1762": the print reads as "1762 text" (where "1762 text" is empty: the print has nothing at the place).
- "other": the print has other words, neither the one nor the other. Give them in "reads".
- "cannot see": the crop does not show the place, or the print cannot be read.

Join the answers for the images with a semicolon, in the order of the images. Example for two images: "1762; 1785".

Write a JSON list to the output file, one object per item, in the order of the batch:
{"id": "...", "answer": "...", "reads": "the words at the place in each image, as printed, joined with a semicolon", "note": "anything unsure, or empty"}
Do not skip an item. If an image does not open, say so in "note" and answer "cannot see" for it.
