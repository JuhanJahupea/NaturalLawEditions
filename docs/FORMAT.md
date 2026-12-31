# Collection format

Version `nle/1`. All files are UTF-8 JSON.

## Layout

```
catalogue.json                  the collection: editions, source texts, reuse tables
collections.json                groups of editions for browsing: traditions and themes (below)
index.html                      landing page, built from catalogue.json
viewer/index.html, app.js       shared viewer: viewer/?ed=<edition id>#<unit id>; reuse list: viewer/?ed=<edition id>&view=list;
                                a translation as the text: viewer/?ed=<edition id>&focus=<lang> (en, fr, ...)
viewer/compose.js               builds display HTML from a text and its marks
editions/<edition id>/
  edition.json                  manifest: metadata, version, divisions, layers, viewer settings
  CHANGELOG.md                  what changed in each version
  text.json                     the base text, one record per unit
  layers/<layer id>.json        standoff layers on the text
  passes/<name>.json            later passes that replace part of what the working edition built (see below)
  provenance/                   inputs kept to check the text against; superseded/ holds the rows a pass replaced
reuse/<from>__<to>.json         reuse table between two texts
skeleton/                       skeletons of texts and skeleton maps between two texts
texts/<text id>/                source texts made for the collection, with a README on copy and method
tools/                          conversion and checks
```

Source texts in `texts/` come in two forms. `nle-transcription/1`: page transcriptions, one record per scan (`scan`, `kind`, `page`, `head`, `body` with marker lines such as `<<§ n>>`, `margin`, `notes`, `catch`, `notes_scan`). `nle-sections/1`: a text taken from a published digital edition, one record per section (`id`, `part`, `label`, `text`, `scan` with the archive.org `item`, `leaf` and `url` of the page of a period edition where the section begins, `approx` where the leaf is placed between its neighbours); `source` names both. `nle-ocr/1`: the OCR text layer of a PDF, one record per printed page (`scan`, `page`, `part`, `head` = the running head line, `text` with the line breaks of the OCR); `source` names the copy and the layer. `nle-quoted/1`: a lost or unreachable text as another text quotes it, one record per passage (`id`, `letter` and its `title`, `journal`, `issue`, `page`, `resolved`, `kind` = `verbatim` or `report`, `text`, `at` = the quoting unit, text or note, character offsets and match, `embedded` = words the passage itself quotes, `note`).

## Collections

`collections.json` (`nle-collections/1`) groups the editions for the collection page. Each collection has `id`, `kind`, `label`, `description` and `editions`, a list of edition ids. `kind` is `tradition` (where and in which school a work was written; each edition is in exactly one) or `theme` (what it is about; an edition may be in none, one or several). The groups are editorial and are not part of an edition: changing them changes no edition's version. The collection page has a drop-down list of traditions and one of themes, and shows each edition's tags; a tag sets its list. `index.html?c=<collection id>` opens the page filtered, and `?c=<tradition id>,<theme id>` filters by both. `python3 tools/check_collections.py` checks that every id names an edition and that every edition has one tradition.

## Identifiers

- **Edition id.** Author and date, lower case: `vattel-1773`.
- **Text id.** Author, short title, date: `wolff-jus-gentium-1749`. Every source text named by a reuse table has a `texts` entry in the catalogue. An edited text uses its edition id.
- **Unit id.** `<division>.<number>` (Vattel: `I.51`) or `<division>.<chapter>.<number>` where numbers restart in each chapter (Burlamaqui: `P2.6.9`). Unit ids are fixed. They are never renumbered. A correction that splits or merges units adds new ids and keeps the old ones as aliases in `edition.json`.
- **Global reference.** `<edition id>#<unit id>`, e.g. `vattel-1773#I.51`. The viewer address takes the same pair: `viewer/?ed=vattel-1773#I.51`.

## Versions

- Each manifest carries `version` and `changed`; each edition folder has a `CHANGELOG.md`. The viewer shows the version at the foot of the panel.
- MAJOR goes up when a unit id is retired or takes a new meaning. MINOR goes up for any other change to the text, its layers or its reuse tables.
- Unit ids are the stable part of a citation. A retired id gets an `aliases` entry pointing to the unit that now holds its text; the viewer and the go-to box resolve it. An id that was reused with a new meaning cannot be aliased; the changelog then lists the old and new ids (Vattel's Préface, 2026-10-22).

## Offsets

Positions are 0-based, end-exclusive offsets into the `text` of a unit or of one of its notes. An offset counts UTF-16 code units. A part names the string: `t` is the unit's main text; `n0`, `n1` … are its notes in order.

## catalogue.json

```json
{
  "format": "nle-catalogue/1",
  "title": "...",
  "editions": [{"id", "path", "author", "authorShort", "title", "short", "imprint", "date", "lang", "status", "menu"}],
  "texts":    [{"id", "sigla", "author", "title", "imprint", "date", "first", "original", "lang", "layer"}],
  "reuse":    [{"path", "from", "to", "rows", "toLayer", "repeats"}]
}
```

`editions.menu` is the edition's label in the viewer's edition menu (default: `authorShort` and `date`). `texts.sigla` are the prefixes of the page ids that name the text in the rows (two projects may use two). `texts.layer` says what text the comparison read (vision transcription, OCR and whose). `texts.first` and `editions.first` (optional): the year of the first printing, where `date` is a later printing. `texts.original` (optional): for a translation, the work it translates, `{title, date, lang}` (same author). The heritage graph places a text by `first`, else `date`, and draws a translation from its `original`. Where `to` is an edition, `reuse.toLayer` says it, since the comparison read the OCR, not the edition's transcription.

## editions/&lt;id&gt;/edition.json

- Metadata of the base witness and of the transcription.
- `version` (MAJOR.MINOR) and `changed` (date). See Versions below.
- `aliases`: retired unit ids mapped to their successors. The viewer resolves them.
- `thumbnail` (optional): an image of the edition (a printer's device, a title), relative to the edition folder. The collection page shows it faintly behind the edition's card and clearly on hover.
- `divisions`: one entry per division, in order: `key` (the first part of the unit id), `label`, `chapters` (true when units are grouped by chapter), `chapterTitle` for a division without chapters, `unitLabel` (`{chap}`, `{n}` from the unit id), `unitMark`, `cite` (`{prefix}`, `{chap}`, `{n}`, `{unnum}`, `{page}`), `railUnits` (true: the contents list shows each unit of the division, with its first words, under its chapter; a paragraph break in them reads as a space). `chapterWord` (optional): the word before a chapter's number in its heading, where the division's chapters are not the viewer's `chapterWord` (Pufendorf's definitions, axioms and observations). A chaptered division may have a chapter `0`, the introduction before its first chapter (Suárez's books and disputations): `introWord` stands in its heading and contents line for "ch. 0", `introLabel` and `citeIntro` replace `unitLabel` and `cite` for its units. `chapterNumbers: false`: the chapters are numbered in sequence only for the unit ids, and the contents list and the chapter heading show no number (Turnbull's propositions, corolaries and queries, whose titles carry their own numbers). Two divisions in a row with the same `label` (the *Passions*' Treatise IV, whose last section is divided by articles and the others by paragraphs) share one heading in the contents list. Each chapter and each listed unit in the contents list has a bar: the share of its text (main text and notes) under the rows the current filters show.
- `layers`: one entry per layer, with the `label` and `tooltip` of its checkbox and `default` (on unless false). The Layers menu shows a box only for a layer that has items in the edition; Possible matches and Attributed only where the edition's rows, or the rows of other editions that reuse it, include such rows. With no box to show, the menu is hidden. A layer with a `file` is a layer file in `layers/`. A layer of `kind: "reuse"` is a view on one reuse table: `table` names it, `family` names the family its checkbox switches.
- `reuse`: `families` (key, label, `chip`, `color`, `dark`, `sourceLabel`) and the wording of the source panel (`baseTag`, `sourceLabel`, `noteLabel`, `partLabels`, `earliest`, `nearer`).
- `viewer`: brand line, start unit, search placeholder, `goto` patterns (a regular expression and an id template; the search box also goes to a unit when the reader types its id or the label the viewer shows for it, and an exact id or label, letter case and spaces aside, comes before the patterns), citation prefix and page pattern, `volumes` (a volume may carry its own `pageLink` template and a `pageMark`, the word shown before a page number in place of the volume key), `pageLink` (template for a scan link), `pageBreak` (the HTML of a page-break marker; its `data-pg` is `{vol}:{scan}` or `{scan}`. A page break whose page has a scan link in the unit's `pages` opens that scan when clicked; the others show no pointer). The marker carries no space outside its span: the space between the two words around a break is part of `text`, before the break's offset, so the text the viewer shows without the markers equals `text`.

## text.json

```json
{
  "format": "nle-text/1",
  "edition": "vattel-1773",
  "titles": {"I.I": "Des Nations, ou Etats souverains.", "...": "..."},   // keyed <division>.<chapter>
  "units": [
    {
      "id": "I.51", "div": "I", "chap": "IV", "n": 51,
      "kind": "section",
      "unnumbered": true,
      "margin": "marginal summary",
      "pages": [{"vol": "T1", "scan": 67, "printed": "65"}],
      "text": "plain text of the unit",
      "i":    [[a, b]],
      "para": [k],
      "pb":   [[at, "T1", 68, "66"]],
      "xr":   [[a, b, "I.50"]],
      "notes": [{"mark": "(*)", "text": "...", "i": [[a, b]], "xr": [[a, b, "II.12"]]}]
    }
  ]
}
```

- `kind`: `section` for a numbered unit, `page` for a unit that is a printed page (the Préface), `front` for unnumbered front matter (Burlamaqui's Avertissement), `heading` for a part, book or chapter heading (number 0). The viewer shows a heading as the title of its chapter (or above it, for a book heading) when the heading has content: English, notes, flags, glosses, divergences or rows. Clicking it opens its panel. Headings do not count as §§ in the meters, the search or the counts.
- `n`: the number the unit carries in the edition. `unnumbered` marks a unit the print gives no number.
- `pages`: the printed pages the unit runs over, with scan numbers.
- `i`: italic ranges. `para`: paragraph starts inside the unit. `pb`: page breaks inside the unit (offset, volume or "", scan, printed page). `xr`: cross-references to other units.
- Text is the reading text: long s resolved, line-end hyphens joined, line breaks removed. Spelling, accents and printed misprints are kept.

## Layers

```json
{"format": "nle-layer/1", "edition": "vattel-1773", "layer": "<layer id>", "kind": "...", "description": "...", "items": [...]}
```

An item names its unit. Where it marks a passage, `at` is a list of `[part, start, end]`.

### `kind: "variants"` (`layers/changes-1773.json`)

One item per change between the base printing and another printing.

```json
{
  "id": "II.45~0", "unit": "II.45", "type": "deleted phrase", "content": "one-line summary", "placed": true,
  "passage": "the passage in the base text", "at": [["t", 120, 214]], "wholeNotes": [0],
  "otherPassage": "the passage in the other printing", "otherPages": "A1.p345 – A1.p346", "otherLink": "url",
  "otherReadings": [["t", 764, " comme les spectres s’évanouissent au lever du soleil "]]
}
```

- `at`: the changed passage in the base text. `wholeNotes`: notes added entire, by index.
- `otherReadings`: readings of the other printing that the base text drops, as `[part, offset, text]`. The viewer shows them struck through at that offset.
- `placed: false` means the change could not be located in the base text. The viewer shows it under the unit while the layer is on.
- `en` (optional): `{"base": "...", "other": "...", "by": "..."}`. `base`: the words of the edition's translation layer for the base passage (parts joined by " … "). `other`: an English of the other reading. `by`: who translated `other`. The card shows both. In the English view (`?focus=en`) the viewer marks the `base` words, found with any spacing nearest the carried-over place, and puts `other` after them, or at the carried-over place, in place of the original's reading.

The manifest entry of a variants layer names its labels: `tag` (the card's chip), `otherTag` (before each other reading, and in the card), `otherTitle` (the tooltip of an other reading), `otherLinkLabel`, and optionally `baseTag` (the card then shows the base passage under it) and `enTag` (the label of `en.other`). `otherLater: true` says the other printing is the later one: its readings and the items not placed show as additions (underlined, in the colour of an addition), not struck through, and the base passages it changes or drops in the colour of a deletion.

An edition may have several variants layers. Each has its own switch, its own list and its own labels on its cards, marks and other readings. A mark is tied to its layer by its item's id, so item ids are unique across an edition's variants layers. Where two layers mark the same characters, the viewer gives the span both ids in `data-v`, in the order they were placed.

### `kind: "comments"` (`layers/divergences.json`)

One item per comment shown under a unit. `family` (optional) gives the note the colour of that source family instead of the layer's. `author` (optional) names the author of a part of the source volume (Leibniz's *Jugement*, Barbeyrac's notes) where it is not the text's author.

```json
{
  "unit": "Prelim.14", "text": "wolff-jus-gentium-1749", "locus": "Jus gentium § 206", "sourceId": "JG.s206",
  "relation": "partly", "severity": 1, "question": "...", "comment": "...",
  "passage": "Vattel's words", "sourcePassage": "Wolff's words", "confidence": 0.55, "links": [["label", "url"]]
}
```

### `kind: "translation"` (`layers/english.json`, `layers/french.json`, ...)

An edition may have any number of translation layers, one per language. The manifest's entry gives `lang` (ISO 639 code; default `en`) and `label` (the name on the switch and the buttons, such as "English"); a second layer with the same `lang` is ignored. The first translation layer of the manifest is the edition's main one: `tools/check_edition.js` compares it as `en` and `fs`, and the translation flags' layer takes its `flagsLabel`. A manifest entry may also give `pageLink` (`url` and `title`, templates with the fields of a unit's `pages` and of its volume) and `volumes` (the archive.org `item` and a `pageMark` such as "t. I" for each `vol`), so that the printed pages of the translation link to their scans.

`source` names the translation. `units` maps a unit id to:

```json
{"page": 68, "sents": ["..."], "notes": ["..."], "fr": [[0, 123]], "align": [[[0], [0]]], "flags": [{"k": 0, "fr": "...", "en": "...", "type": "shift", "sev": 2, "note": "..."}]}
```

- `page`: page of the printed translation. `sents`: sentences of the main text. `notes`: footnotes, not aligned.
- `fr`: sentence spans in the unit's `text` (the original's sentences, whatever its language). `align`: groups of `[[original sentence indices], [translation sentence indices]]`. A group with no original sentence is translation with no original; one with no translation sentence is original with no translation.
- `flags`: translation problems. `k` is the index of the alignment group. `fr`: the words of the original; `en`: the words of the translation.
- `pages` (optional): the printed pages of the unit's translation with their scans, `[{"vol": "DEV56T1", "scan": 180, "printed": "100", "leaf": 179}]`. The viewer lists them under the unit, each a link to its scan where the layer has a `pageLink`.
- `alignBy` (optional): who made the unit's `align` where readers replaced the machine's groups, such as "Claude Sonnet, checked by Claude Opus".
- `margin` (optional): the translation's marginal summary, shown in place of the original's when the translation is the text.
- Sentences may carry the page numbers of the printed translation as `<412>`. Where the unit has `pages`, any page it lists may stand so, such as `<[xlv]>` for a page printed without its number. The viewer takes them out of the text and shows them as page breaks, linked to the scan where the layer has a `pageLink`.

The viewer's switch (`?focus=<lang>`) offers the original and each translation, and shows the chosen translation as the text. Each unit's translation is rebuilt with the marks of the original:
- reuse rows, variants and glosses: a position inside an aligned group of original sentences goes to the same proportion of the group's translation, moved to the nearest word boundary. A mark on original sentences with no translation is dropped. The ends of a mark are approximate; the sentences it falls in are not.
- paragraph breaks: at the sentence of the translation that starts nearest the carried-over position.
- cross-references: the target's number, found inside the aligned group.
- translation problems: their words in the translation, found inside the group, else the nearest in the unit's translation, else in its notes, and marked there.
- variants: an item's `en` (above) is the English, used in the English layer only; in another translation its marks are carried over like the others.
- notes: the translation's notes, not aligned, with no marks but the translation problems found in them. The original's notes follow when they carry marks. When the translation has notes of its own, the original's are in a folded box, opened while it holds marks of a layer that is on (reuse rows the filters show, variants, glosses) until the reader opens or folds it.

In the original, each unit has a button for each translation it has, and the translation problems of all its translations are marked and listed (with the translation's label where the edition has more than one). With a translation as the text, a unit has a button for the original and lists that translation's problems. The reuse cards in the panel add the sentences of the translation shown that are aligned with the row's passage. Selected text in the original offers each translation of the unit; selected text of a translation opens the original sentences aligned with it.

### `kind: "glosses"` (`layers/glosses.json`)

English translations of passages in Latin, Greek and other languages than French. `items`:

```json
{"id": "g12", "unit": "II.112", "at": [["n0", 15, 140]], "lang": "la", "text": "...", "translation": "...", "source": "Cicero, De officiis III.29", "note": "..."}
```

- `at`: the passage (one range). `lang`: ISO 639 code (`la`, `grc`, `en`, ...). `text`: the passage as it stands in the unit. `source` (optional): the author and work quoted, where the edition names them. `note` (optional): a misprint, a doubtful reading, a translation choice.
- The viewer underlines the passage (dotted), shows the translation on hover and lists the edition's translations under each section. A click on the passage shows its gloss in the side panel, with a button for all the glosses of the unit; on a reuse underline, the gloss and the underline's rows, the shorter passage first; on a translation divergence, the compared passage with the gloss under it. The layer is left out of `?asbuilt=1`.

## Viewer options and heritage

- Options menu: the parts of the interface the reader shows or hides (summaries, notes, page breaks, section tools, counts, meters, skeleton stripes and notes, the contents column, the side panel, and so on), with theme and text size. Stored in the browser for every edition (`localStorage` key `nle:ui`). The root element carries `nx-<key>` for each hidden part.
- Heritage graph: the list view's "Sources used" tab opens with a graph of the texts the rows draw on, one lane per text, placed by year (`first`, else `date`). Its links come from the data:
  - reuse rows of the edition, width by count, under the filters and the chosen chapter;
  - a translation from its `original`;
  - earlier witnesses: a row's `earliest.witness` ("Grotius 1625" goes to the original of that year; "Barbeyrac note", "ancient: …", "modern: …") and `quoting`;
  - `repeats`;
  - the reuse tables of another edition between two texts of the graph (e.g. Burlamaqui 1747's tables, in Vattel's graph);
  - skeleton maps of the edition.
  A click on a text's row lists its rows only. The lines take no clicks; a text's tooltip lists its lines.

## Corrections (`corrections.json`)

Corrections to the working edition that the converter applies before it builds the text, and that `tools/check_edition.js` applies to `data.json` before comparing.

```json
{"format": "nle-corrections/1", "edition": "vattel-1773", "description": "...",
 "noteMoves": [{"from": "IV.92", "note": 0, "mark": "(a)", "to": "IV.91", "cont": [], "start": "Idem, ibid.", "page": "268", "reason": "..."}]}
```

- `noteMoves`: a footnote attached to the wrong section. `from` and `note` name it by section and index in `data.json`; `cont` lists the continuation notes that go with it; `mark` must match; `to` is the section whose call it answers. A note moved back to the section before goes after that section's notes, one moved forward before them. Reuse rows and 1773 changes marked inside the note move with it.
- `rowEdits`: changes to reuse rows of `data.json`, named by id: `label`, `status`, `audit`, `labelCheck`, `locus`, `locusCheck`. Rows of later passes are edited in their pass files.

## Title pages (`titlepage.json`)

Named by `titlePage` in `edition.json`. One page per volume:

```json
{"format": "nle-titlepage/1", "edition": "vattel-1773", "description": "...",
 "pages": [{"vol": "T1", "before": "Pref.1", "scan": 1, "image": "images/title-T1.jpg", "source": ["MDZ bsb10725331, scan 1", "url"],
            "lines": [["LE DROIT", "xl"], ["Appliqués à la conduite & aux affaires des nations", ""], ["", "rule"]]}],
 "notes": ["..."]}
```

- `before`: the unit the title page stands before in the viewer. `label` (optional): the title page's name in the contents list, where an edition has title pages of more than one book. `image`: the scan, relative to the edition folder; `source` names the copy and links to it.
- `lines`: the printed lines in order, each `[text, style]`. Styles: `xl` large capitals, `deco` decorated capitals, `caps` spaced capitals, `icaps` italic spaced capitals, `s` small type, `it` italic (`<r>…</r>` marks roman type inside it), `device` a description of the printer's device, `rule` an ornamental rule, `""` roman. Diplomatic: long s as ſ, small capitals as capitals.

## Reuse tables

`reuse/<from>__<to>.json` holds the reuse found between two texts. Rows are anchored in the units of `from`. `to` is the other text: by default the earlier source that `from` draws on; with `"direction": "derivative"` the later text that repeats `from` (Burlamaqui's *Principes du droit politique*, 1751).

```json
{
  "format": "nle-reuse/1",
  "from": "vattel-1773", "to": "wolff-jus-gentium-1749",
  "rows": [
    {
      "id": 0, "unit": "Prelim.1", "at": [["t", 120, 214]],
      "family": "W", "work": "Wolff, Jus gentium (1749)", "locus": "§ 9", "page": "JG.pdf34", "inNote": false,
      "label": "close paraphrase", "confidence": 0.55, "status": "match", "step": "3b",
      "passage": "Vattel's words", "source": "the source's words", "french": "working French of a Latin source",
      "reason": "the judge's reason", "links": [["PDF p. 34", "url"]],
      "earliest": {"witness", "locus", "passage", "latin", "nearest", "reason"}
    }
  ]
}
```

- Row ids are unique for a `from` text across all its tables.
- `family` groups rows by author for the viewer filter. A table between two physical texts can hold more than one family (Grotius and Barbeyrac's notes in the same 1724 volume).
- `status`: `match` (confidence ≥ 0.5), `possible` (0.3–0.5) or `rejected` (an audit found that the passages do not match; the viewer does not show the row). `step` names the pipeline step in the method log.
- `earliest`: where an earlier text (Grotius 1625, Pufendorf 1672) already holds the passage.
- `at` is empty for a row the build could not place on the letters of the text. `where` then says `margin` (the passage is in the marginal summary) or `unplaced`.
- `toUnit` and `toScore`: where `to` is an edition, the unit of that edition that holds the source passage, set by `tools/link_editions.py`. It takes the units printed on the row's page or the next, and keeps the one holding the largest share of the source passage's 5-letter sequences (accents folded, long s and f as one letter), if that share is at least 0.5. The viewer turns the source citation into a link to `viewer/?ed=<to>#<toUnit>` and lists the row under that unit as "reused in".
- `repeats`: where `to` is a later text that repeats an edition (Burlamaqui's PDP 1751 repeats his 1747 text), the unit of that edition the source passage repeats: `{edition, unit, route, score}`. Route `table`: the edition's own table for the later text has a row on the same page whose passage overlaps (≥ 0.5). Route `text`: the passage's wording stands in that unit (≥ 0.7). Route `translation`: `to` translates the edition § by § (Barbeyrac's *Devoirs*, Grotius and Pufendorf), and the row's locus names the § (`tools/transcription/off_map.py`, `jbp_map.py`, `djn_map.py`; Barbeyrac's Cumberland by hand, `cum44_map.py`); `locus` (optional) is the § of the translation where the passage stands, where the row's own `locus` names another. Set by `tools/link_editions.py` (`--to <text>` limits it to the tables on that text); the catalogue entry of such a table carries `repeats: <edition>`. The viewer shows the link and lists the row under that unit as "reused in … through PDP 1751".
- Optional fields: `nearer` (`DNG` or `Devoirs`: which of the two Pufendorf texts the wording is nearer), `quoting` (an author quoted inside the source passage), `noteRef`, `sourcePart` (the part of the source volume: `barbeyrac_note`, `reflexions`, …), `relation` (in a table whose header lists `relations`), `review` (a second judge's verdict on a row the first judge rated possible: `{step, verdict, confidence, reason, date}`; verdict `keep`, `commonplace` or `drop`; dropped rows are not in the table), `audit` (a verdict of an audit, `audit/`: `{verdict, reason, date, labelWas, statusWas, earlier}`; verdict `right`, `weak` or `wrong`; `labelWas` is the label before an audit changed it; `statusWas` is the status before the audit changed it (a weak match row becomes `possible`, a wrong row `rejected`); `earlier` is an earlier audit's verdict, reason and date), `labelCheck` (a label changed by the label check, `audit/`: `{was, reason, date}`), `locusCheck` (a corrected locus: `{was, date}`; `was` is the old locus, a § the source passage only cites), `attributed` (the author names the source for this passage: `{form, cue, cuePart, confidence, reason, review}`; `review` is a second reader's verdict, `correct` or `unsure`; form `quotation` or `reference`; `cue` is the edition's words that name the source, in part `cuePart`; copied from `passes/attributions.json`).
- Attributed rows: rows with `attributed` and rows labelled `citation`. The viewer marks their passages with a dotted underline and hides them when "Attributed" is off.
- Citation rows of the citation graph (label `citation`, step `CG`, in `passes/additions.json`). A citation row says two things. The edition names a place in another text of the collection, by author and locus ("l. 15. D. præscript. verbis", "D. Thomas 1. 2. q. 94. ar. 4. ad 1."). A reader found that the cited unit holds the point the edition cites it for. A reuse row says something else: the two texts share wording, found by comparing them, whether or not the author names the source. A citation row stands whether or not the words are shared. The edition may cite a place it does not quote, or give its sense in other words. Fields: `citation` is the citation as printed. `locus` is the cited unit; where `to` is an edition, `toUnit` is the same unit. `passage` is the edition's words that the citation supports, as the reader gave them, found in the unit: in the note that holds the citation, or in the text the note is called from. Where they are not found as written, `passage` is the citation itself. `source` is the reader's words from the cited unit. `reason` gives the point and the reader's reason. `confidence` is the reader's; `status` is `match` at 0.5 or more, else `possible`. `page` is empty. Scripts find the citations and resolve each to units (`tools/transcription/cg_extract.py`, `cg_targets.py`, `cg_sources.py`). Claude Sonnet reads each against the citing passage and the cited unit. Claude Opus reads a third of them again, and every case Claude Sonnet calls unsure. A row is made only where the last reading says "holds" (`tools/transcription/cg_rows.py`). No row is made for a citation whose place an S row of the same table already holds in the same unit, or for a second citation of the same place in the same part of a unit. Nor is one made for a citation of a commentary on the cited place (Baldus on a law of the Codex, the commentators on Thomas) or of an annotator's note that the collection does not hold. A table may hold both kinds of row. A table whose only rows are citation rows was made for them: the edition has no rows of shared wording against that text. Its header `description` says so (`tools/transcription/cg_tables.py`). Citation rows of other steps (`C`, `T`, `M` and others) come from an edition's own citation pass; its method log describes them.
- A table header can carry `sourceLabel`, the label the viewer puts on the table's source passages (it overrides the family's and the edition's).
- A table header can carry `dating`, where the text it names is dated after the edition: a later printing, a later translation or a later work (`tools/source_dating.py`, applied by `tools/link_editions.py`). `work` is the label the viewer shows in place of the rows' `work`; `note` gives the dates and what the rows show (shown in the row card and on hover); `via: "original"` means the edition can only have drawn on the original (catalogue `original`), so the heritage graph draws the rows from it. The rows themselves are unchanged. Twenty tables carry it: *De officio* 1673 against Barbeyrac's Pufendorf (1734; the Latin of 1688) and Grotius (1724); three tables against Barbeyrac's *Devoirs* in the printing of 1756; Burlamaqui 1747 against Pouilly (Dublin 1749), the *Élémens* (1783) and the *Principes du droit politique* (1751); Wolff's *Jus gentium* 1749 against the *Institutiones* (1750); Pufendorf's *Elementorum* 1672 against his *De officio* (1673); Hutcheson's oration *De naturali hominum socialitate* (1730; the reprint of 1756) and *Synopsis metaphysicae* 1744 against his *Institutio* (1745); Grotius's *De veritate* (the printing of 1724) against the notes of *De iure belli ac pacis* (1642; the edition of 1646); Bellarmine's *Tractatus* 1610 and Suárez's *Defensio fidei* 1613 against *De laicis* (the Paris edition of 1620); Bayle's *Commentaire philosophique* 1686 against Barbeyrac's Pufendorf (1734) and Grotius (1724), which quote it. Millar's *Historical View* (1803) and *Ranks* (1806) against each other: Ranks first appeared in 1771, the *Historical View* in 1787. Turnbull's *Christianity* (1732) against his *Miracles* (1731; the edition of 1739).

## Later passes

A working edition is converted once from its `data.json`. A later pass replaces part of it without touching the rest: a new transcription of a source, judged again. It sits in `editions/<edition>/passes/`:

- `<text id>.json`: `{"format": "nle-pass/1", "edition", "text", "date", "textLayer", "table": {...}, "rows": [...]}`. The converter writes `rows` as the reuse table for that text, with the header fields in `table` (`pass`, `steps`, `description`, `sourceLabel`), and sets the catalogue's `layer` for the text to `textLayer`. The rows `data.json` holds for that text go to `provenance/superseded/<from>__<to>.json`. Row ids of a pass start above every id of the working edition. Rows of a pass quote the edition exactly: `passage` is the text at `at`.
- `divergences-<text id>.json`: `{"format": "nle-pass/1", "edition", "text", "source", "items": [...]}`, items of the comments layer for that source. The converter adds them to `layers/divergences.json`.
- `attributions.json`: `{"format": "nle-pass/1", "edition", "date", "description", "attributions": [{"text", "unit", "page", "passage", "source", "form", "cue", "cuePart", "confidence", "reason"}]}`. Each item names one reuse row by text, unit, page and both passages. The converter (`tools/nle.py`, `write_tables`) copies it onto that row as `attributed`; an item with no row stops the build.
- `additions.json`: `{"format": "nle-additions/1", "edition", "date", "description", "steps", "rows": [...]}`. Rows added to tables after the audits; each row names its table in `table` (a text id). The converter appends them to that table, after its other rows, and adds their `steps` to the table header and their step keys to `addedSteps`. Row ids start above every other id of the edition.

`tools/check_edition.js` loads the viewer twice. With `?asbuilt=1` the viewer swaps each pass table back for its superseded rows and leaves out the glosses and the marks of translation flags in the original; that edition must rebuild `data.json` exactly. Without it, every pass row and item must appear as the pass file has it, and every attribution must sit on exactly one row.

## Reports and essays (`reports/index.json`)

```json
{"format": "nle-reports/1", "reports": [{"id": "vattel-jus-gentium", "kind": "report", "title": "...", "summary": "...", "date": "2026-11-22",
  "file": "vattel-jus-gentium.md", "editions": ["vattel-1773"], "texts": ["wolff-jus-gentium-1749"], "versions": {"vattel-1773": "1.19"},
  "generator": "tools/reports/vattel_jus_gentium.py"}]}
```

- `kind`: `report` (built by a script from the data; `generator` names it) or `essay` (one argument from the editions and the literature; cites units as `../viewer/?ed=<edition>#<unit>`).
- `file`: Markdown in `reports/`, shown by `reports/?r=<id>`. Figures sit beside it.
- `reports/data/`: data a report draws on that is not in an edition. `vattel-american-citations.json` (`nle-citations/1`) lists the §§ of *Le droit des gens* that American writers cited in 1762–1776, as three studies report them: `citations` (`scholar`, `page`, `document`, `author`, `date`, `locus` as printed and normalised, `loci` as single §§, `explicit`, `argument`, `vattel_text_used`, `note`), `hypotexts` (§§ the studies propose as sources of documents that do not cite Vattel), `advertisements`, and `meta` (conventions and discrepancies between the studies).
- `reports/data/vattel-american-reuse.json` (`nle-american-reuse/1`): passages of Vattel reused in American documents of 1762–1776, from a search of the volumes in `corpus` (archive.org ids; `cuts` says which parts of the collected writings were searched). Each of `reuses`: `doc`, `author`, `document`, `date`, `unit`, `label`, `named`, `american` and `vattel_1797` (the two passages), `french` (the words of 1773 that the English renders), `relation` (`wolff`, `wolff-loose`, `against-wolff`, `other`, `own`, or two joined by `+`), `sources` (the edition's rows that cover the French words), `edition` and `pages`, `in_studies` (reported by Ossipow and Gerber, Somos or Schmeeckle), `found_by` (`retrieval` or `search`), `en1760` and `en1797` (the share of the American passage's word 4-grams found in the 1760 translation and in the section's 1797 text), `note`. `tools/american/` builds it.
- `editions/vattel-defense-1741/provenance/reuse/<to>.json` (`nle-reuse-rows/1`): the reuse rows of the Défense before the edition build, one file per source; rows as in `nle-reuse/1` without `at`, plus `where` (text or note), `stance` (`adopts`, `rejects`, `neutral`), `via` (an intermediary, Roques), `review` (the check's verdict) and `key` (the judge batch and row). `tools/transcription/def41_merge.py` writes them.
- `editions/vattel-defense-1741/provenance/divergences.json` (`nle-layer-items/1`): the items of the Défense's divergence layer before the edition build (fields as in the comments layers: `unit`, `text`, `locus`, `sourceId`, `relation`, `severity`, `question`, `comment`, `passage`, `sourcePassage`, `confidence`, `family`). `tools/transcription/def41_div_write.py` writes it.
- `editions/vattel-defense-1741/provenance/citations.json` (`nle-citations/1`): the gold set of the Défense, every explicit citation in its text and notes. Each of `citations`: `unit`, `where` (`text` or `note (a)`), `raw` (the words as printed), `author`, `work`, `locus`, `container` (where the cited text is printed, if Vattel says), `kind` (`reference` or `quotation`), `resolved` (an Ibid. or bare page resolved from context), `note`. `summary` counts by author and work; `wolff` lists the Wolff loci by work. `tools/transcription/gold_def41.py` builds it.
- `versions`: the edition versions the text was built or written against. The collection page and the report page mark a report whose editions have a newer version: a data report is then built again, an essay read again.

## Skeletons (`skeleton/`)

The ordered list of what a text treats, section by section, and maps that align two such lists. A map shows borrowed structure (the order of topics) whether or not the two texts share wording. `skeleton/README.md` gives the method and its accuracy.

- `skeleton/<text id>.json` (`nle-skeleton/1`): `nodes` in the order of the text. Each node has:
  - `id`: the unit id for an edition; for a source text, the locus as the reuse tables write it;
  - `level` (1 division, 2 chapter, 3 section) and `parent`;
  - `label`: the summary printed beside the section, cleaned; where the print has none, the section's first sentence;
  - `labelSource`: `margin`, `title` or `lead`;
  - `lang`;
  - `lead`: the first sentence;
  - for a Latin text, `labelFr` and `leadFr`: French renderings by a model reader, with `labelFrSource` `model`.
- `skeleton/<a>__<b>.json` (`nle-skeleton-map/1`): a later text `a` against an earlier text `b`.
  - `method`: the parameters.
  - `anchors` [a id, b id, cosine]: the `k` nearest `b` sections of each `a` section.
  - `blocks`: runs of `a` sections that follow runs of `b` sections in the same order. Each has `chain`, `a` and `b` (first and last id), `aIndex`, `bIndex`, `score`, `p` (share of shuffles whose best chain scores as high), `transposed` and `pairs` [a id, b id, cosine].
  - `insertions`: `a` sections in no block.
  - `omissions`: `b` sections in no block's span.
  - `chains` and `chainsKept`: the counts before and after the shuffle test.

  `tools/skeleton/align.py` writes it. `tools/reports/skeleton_report.py` writes the data report and dot plot.
- `skeleton/<a>__<b>.view.json` (`nle-skeleton-view/1`): the part of a map the viewer reads. `tools/skeleton/view_extract.py` writes it from the map and the two skeletons.
  - `bOrder`: `b`'s section ids in order.
  - `bLabel`: `b`'s labels, the French rendering for a Latin text, cut to 140 characters.
  - `aligned` {a id: [b id, `a` or `i`, block]}: the aligned place of each `a` section inside a block. `a`: the section is an anchor of the block; `i`: placed by interpolation between two anchors.
  - `best` {a id: [b id, cosine]}: the nearest `b` section.
  - `blocks` [first a, last a, first b, last b].

  The viewer loads the view files of the maps whose `from` is the edition (catalogue key `skeletons`). It draws three things:
  - a stripe per map beside each chapter in the contents rail: the share of the chapter's sections in a block, darker where a reuse row of that source sits within 3 sections of the aligned place;
  - a note under a section that stands in a block with no such row: "in order with …";
  - a dot plot per chapter and source (`viewer/?ed=<edition>&view=skeleton&ch=<chapter>&to=<text id>`): the edition's sections across, the source's sections down. A click on a stripe opens it.

## Genealogies of issues (`issues/<id>.json`)

One question followed through the collection's texts. `tools/issues/issue_cand.py` gathers candidate reuse rows and divergence notes; model readers tag each with the issue and one sub-issue (`tools/issues/ISSUE_TAG_PROMPT.md`; the tags are kept in `audit/`); `tools/issues/issue_build.py` writes the file.

- `subs`: the sub-issues, `{id, label}`. A passage belongs to every sub-issue its links carry.
- `columns`: a text, or a part of a volume (Barbeyrac's notes, Leibniz's *Jugement*, his *Réflexions*), with the date of first printing and its author, in date order.
- `nodes`: `{id, col, label, full, text, link, subs}`. An edition's unit (`ed:<edition>#<unit>`) or a source passage (`src:<column>|<locus>`).
- `edges`: `{from, to, rel, n, subs, items}`, from the later passage to the earlier. `rel`: `takes` (translation, paraphrase, shared argument), `quotes` (verbatim), `cites`, `rejects` (open disagreement), `diverges` and `partly` (divergence notes), `note` (a Barbeyrac note on its §). `items` are the rows and notes behind the link, with both passages.
- `issues/index.json` lists the issues for the collection page.

