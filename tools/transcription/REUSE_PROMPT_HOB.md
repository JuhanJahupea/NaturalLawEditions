# Shared wording of Hobbes's *Leviathan* (1651) with earlier texts: keep or drop

A screen found the places where Leviathan (London 1651) and an earlier text share runs of four words or more (old spellings folded). The earlier texts: Hobbes's own Humane Nature (the first part of his Elements of Law, written 1640, printed 1650; here the London 1684 printing), which Leviathan reworks in chapters 1-16; the Latin of Cicero, Seneca, Justinian and Aquinas; and the editions of the collection printed before 1651 (Grotius, Suárez, Bellarmine and others). You read each candidate and decide.

Input (one text file, path given): CANDIDATES. Each gives the key, the source and its place, the Leviathan unit and the number of matched words; LEVIATHAN: Hobbes's context with the matched words in [[ ]]; SOURCE: the source's context with the matched words in [[ ]].

For each candidate decide:
- `keep`: Hobbes takes these words from this source. Give `label`: `parallel` (his own earlier sentence, carried over or reworked: Humane Nature only), `quotation` (the source's words, given as its own), `close paraphrase`, `loose paraphrase`.
- `drop`: the words are a phrase both use for their own purposes: a Bible verse both quote (Leviathan quotes Scripture in English; a verse Humane Nature also quotes is not a borrowing from it), a set phrase, a title.

## How to work

Your message gives the input file and the output file. Read the input file with the Read tool (in parts with offset and limit if it is long), decide, and write the output file once with the Write tool, as JSON. Do not run scripts or shell commands, do not open any other file.

Output: `{"items": [{"key", "verdict", "label", "confidence", "reason"}]}`, one per candidate, `key` copied exactly; `verdict` keep or drop; `confidence` 0.5-1; `reason` one short sentence. When done, reply with one line: candidates, keep / drop.
