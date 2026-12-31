# Paragraphs of the preface: Pufendorf, *Elementorum jurisprudentiae universalis* (Cambridge 1672)

The preface fills six pages (scans 11 to 16). The transcription has the text line by line, as printed, but no paragraph marks. Find where the print begins a new paragraph.

## Input

One JSON file, path given. For each page: `scan`, `image` (the page image), `lines` (the transcription, numbered from 1, with long s as ſ and the italics marks taken out) and `look_closely` (lines that follow a line ending with a full stop; they are only a hint).

On scan 11, line 1 is the heading "PRÆFATIO." and line 2 begins the preface.

## What to do

1. Read the input file. Then open each page image with the Read tool.
2. Match the numbered lines to the lines of the image. If the transcription divides a line differently from the print, say so in `line_notes`.
3. For every line, decide whether it begins a new paragraph. In this print a paragraph begins on a new line. Its first line is set in from the left edge of the text, or the line before it ends well short of the right edge, or both. A sentence that begins in the middle of a line does not begin a paragraph, even after a wide space. Report wide spaces in the middle of a line in `notes` only.
4. The last line of the preface (scan 16) ends short; that is not a paragraph mark.
5. Do not correct the words of the transcription. Report a wrong word in `notes` if you see one.

## Output

Write one JSON file, path given, once, with the Write tool:

```json
{"pages": [
  {"scan": 11, "paragraph_lines": [2], "line_notes": "", "notes": ""},
  ...
],
 "evidence": [{"scan": 12, "line": 19, "paragraph": true, "why": "indented about two letters; line 18 ends a third short"}]
}
```

- `paragraph_lines`: the numbers of the lines that begin a paragraph on that page (scan 11 includes 2). An empty list if none.
- `evidence`: one entry for every line in `look_closely` and every line you put in `paragraph_lines`: `paragraph` true or false, and what you see (indent, short line before, none).
- Do not run scripts or shell commands and do not open other files. When done, reply with one line: the paragraph starts found, as scan:line.
