# Hooker, *Of the Laws of Ecclesiastical Polity*, Books I and III (Keble, Oxford 1888)

A source text for the collection: the sections of Richard Hooker's *Laws of Ecclesiastical Polity* that Locke quotes in the Second Treatise of Government (edition `locke-two-treatises-1764`). Built by `tools/transcription/lok_hooker.py --text`.

| File | What it is |
|---|---|
| `HOO88.json` | `nle-sections/1`: 11 sections of Book I (chapters 6, 7, 8, 10, 16) and Book III (chapter 9), one record a section, with the page of 1888 where it begins, the leaf of the scan, and the sections of Locke that quote it (`quotedIn`). |

## Copies

- Text: Online Library of Liberty, title 921, `Hooker_0172-01.xml` (S3 bucket of the OLL), the XML of *The Works of that Learned and Judicious Divine, Mr. Richard Hooker*, arranged by John Keble, 7th edition, revised by R. W. Church and F. Paget, vol. 1 (Oxford: Clarendon Press, 1888). Saved in `work/locke/hooker/`, not kept in the repository.
- Page images: archive.org [worksofthatlearn0000hook_i4b6](https://archive.org/details/worksofthatlearn0000hook_i4b6), the same volume. Each section is placed on the leaf whose OCR holds most of its first fifteen words of four letters or more (all 11 found with 12 or more of the 15).

## Method

- The XML of Books I and III is cut at Keble's chapter numbers and section numbers ([2.], [3.] ...). Three section numbers that stand as text at the head of a paragraph are read as numbers. Ids: book, chapter, section (`I.10.4`).
- Left out: Keble's notes and references, the marginal summaries, his additions in square brackets, and the lists of contents.
- Locke cites Hooker by the book and "sect." of the editions of his time ("Eccl. Pol. l. i. sect. 10"). Their "sect." is Keble's chapter.
- The reuse comparison read all of Books I and III (167 sections, `work/locke/hooker/segments.json`); this file keeps the sections the kept rows name.

## Limits

- Keble's text, with modern spelling. Locke quotes an edition of the seventeenth century (he does not say which), in its spelling.
- The text is not collated with the page images.
