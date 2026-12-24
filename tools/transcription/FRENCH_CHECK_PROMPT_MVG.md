# Check of the French of Mackintosh's *Vindiciae Gallicae* (London 1791), letter by letter

The input file lists ITEMS where two readings of the same printed stretch differ. READING A is the edition's text; READING B is a first reader's transcription of the page image. WHERE THEY DIFFER lists the differing words. The IMAGES are crops of the page from two copies of the same printing; copy 1 is the base, copy 2 helps where copy 1 is faint.

For each item, look at each difference on the images, letter by letter and accent by accent, and say what the print has.

- The print often leaves accents out or sets them where modern French does not. Do not correct, modernize or complete anything: give what is printed, misprints included.
- Ignore: long s (write s), italics, the quotation marks the print repeats at the start of each line, the hyphen of a word divided at the end of a line, the shape of quotation marks and apostrophes, small capitals against capitals.
- Where a difference falls on something to ignore, say so.
- Look at the whole item for any other difference between READING A and the print that both readings missed.

## How to work

Read the input file with the Read tool, then the images with the Read tool. Do not run scripts or shell commands and do not open other files. Write the output file once with the Write tool, as JSON:

`{"items": [{"id": "F01", "print": "the whole stretch as printed", "verdicts": [{"a": "words of A", "print": "what the print has", "sure": true}], "note": ""}]}`

`print` is the whole stretch from the first to the last word of READING A, as printed (the rules above). `verdicts` has one entry for each difference listed and each other difference you find. Reply with one line: items, differences where the print agrees with A, with B, with neither.
