#!/usr/bin/env python3
"""Pufendorf, De jure naturae et gentium (siglum DJN88): page OCR from an archive.org djvu.xml.

Usage: python3 -I tools/transcription/djn_ocr.py <djvu.xml> <out.json>

Writes {"source": <file>, "leaves": [{"leaf": n, "lines": ["...", ...], "words": n}]}.
Leaf n is the n-th OBJECT of the file, counted from 0 (archive.org leaf numbers).
The OCR is a witness for the QC step, never a text source.
"""
import json
import sys
import xml.etree.ElementTree as ET


def main():
    src, out = sys.argv[1], sys.argv[2]
    leaves = []
    leaf = -1
    for ev, el in ET.iterparse(src, events=("start", "end")):
        if ev == "start" and el.tag == "OBJECT":
            leaf += 1
            lines = []
        elif ev == "end" and el.tag == "LINE":
            words = [w.text or "" for w in el.iter("WORD")]
            lines.append(" ".join(w for w in words if w))
            el.clear()
        elif ev == "end" and el.tag == "OBJECT":
            leaves.append({"leaf": leaf, "lines": lines,
                           "words": sum(len(x.split()) for x in lines)})
            el.clear()
    json.dump({"source": src.split("/")[-1], "leaves": leaves},
              open(out, "w", encoding="utf-8"), ensure_ascii=False)
    print(out, len(leaves), "leaves")


if __name__ == "__main__":
    main()
