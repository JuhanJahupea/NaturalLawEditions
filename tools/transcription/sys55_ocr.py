#!/usr/bin/env python3
"""Hutcheson, A System of Moral Philosophy (Glasgow 1755; sigla SYS55I, SYS55II): page OCR from the archive.org djvu.xml.

Usage: python3 -I tools/transcription/sys55_ocr.py

Reads work/sys/ia/systemmoralphilo0<v>hutc/systemmoralphilo0<v>hutc_djvu.xml (University of California copy) and writes
work/sys/sys55/ocr/SYS55I.json and SYS55II.json: {"source", "leaves": [{"scan": n, "lines": [...], "words": n}]}.
scan is the archive.org leaf number (the number of the djvu page and of the jp2 file; the BookReader page index is scan - 1).
The OCR reads long s as f. It is a witness for the page map and the QC, never a text source.
"""
import json
import os
import re
import sys
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import WORK  # noqa: E402

VOLS = {'SYS55I': 'systemmoralphilo01hutc', 'SYS55II': 'systemmoralphilo02hutc'}


def main():
    out_dir = os.path.join(WORK, 'sys', 'sys55', 'ocr')
    os.makedirs(out_dir, exist_ok=True)
    for vol, ia in VOLS.items():
        src = os.path.join(WORK, 'sys', 'ia', ia, ia + '_djvu.xml')
        leaves = []
        for ev, el in ET.iterparse(src, events=('start', 'end')):
            if ev == 'start' and el.tag == 'OBJECT':
                scan = int(re.search(r'_(\d+)\.djvu', el.get('usemap')).group(1))
                lines = []
            elif ev == 'end' and el.tag == 'LINE':
                words = [w.text or '' for w in el.iter('WORD')]
                lines.append(' '.join(w for w in words if w))
                el.clear()
            elif ev == 'end' and el.tag == 'OBJECT':
                leaves.append({'scan': scan, 'lines': lines, 'words': sum(len(x.split()) for x in lines)})
                el.clear()
        out = os.path.join(out_dir, vol + '.json')
        json.dump({'source': ia + '_djvu.xml', 'leaves': leaves}, open(out, 'w', encoding='utf-8'), ensure_ascii=False)
        print(out, len(leaves), 'leaves', leaves[0]['scan'], '-', leaves[-1]['scan'])


if __name__ == '__main__':
    main()
