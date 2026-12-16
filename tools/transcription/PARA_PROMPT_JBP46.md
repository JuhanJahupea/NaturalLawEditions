# Paragraph starts in the dedication and the Prolegomena of Grotius, *De iure belli ac pacis* (Amsterdam 1646; siglum JBP46)

The pages of your list were transcribed into `/home/user/NaturalLawEditions/work/tr/JBP46/s<NNNN>.json` (body: the text, one printed line per "\n"-separated line, with marker lines such as "<<P>>"). The first readers did not mark where the paragraphs begin. You find them in the images.

For each scan in your list:
1. Read the image `/home/user/NaturalLawEditions/work/scans/img/JBP46/p<NNNN>.jpg` and the file `/home/user/NaturalLawEditions/work/tr/JBP46/s<NNNN>.json`.
2. A paragraph begins on a line whose first word is indented (set in from the left edge of the text block), or that opens with a large initial. A line that continues a paragraph starts at the left edge. Verse quotations, set in from both sides, are not paragraphs: the line after a verse quotation begins a paragraph only if it is itself indented.
3. List the body lines (1-based, counting the "\n"-separated lines of the file's body, marker lines included) on which a paragraph begins. Leave out lines that already follow a "<<P>>" line. Copy the first words of each line, so the line can be checked.

Write ONE file with the Write tool, `/home/user/NaturalLawEditions/work/tr/JBP46_para/<batch>.json`:
{"batch": "<batch>", "pages": [{"scan": 16, "starts": [{"line": 12, "words": "Sed vero ut"}]}]}
A page whose paragraphs all continue from the page before: "starts": []. Do not edit the page files. Reply with ONE line: "<batch>: <n> pages, <n> paragraph starts".
