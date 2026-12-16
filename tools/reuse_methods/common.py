# common.py: shared helpers of the reuse-methods experiment. Folding with an offset map back to the original text, I/O.
import os, sys, json, re, unicodedata
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'transcription'))
from paths import ROOT, WORK
D = os.environ.get('RM_DIR') or os.path.join(WORK, 'rm')   # RM_DIR=work/rm2: the screen of the rest of the book
def load(name): return json.load(open(os.path.join(D, name)))
def save(name, x): json.dump(x, open(os.path.join(D, name), 'w'), ensure_ascii=False)
REP = {'ſ': 's', 'œ': 'oe', 'Œ': 'oe', 'æ': 'ae', 'Æ': 'ae', '&': 'et', 'y': 'i', 'Y': 'i'}
def fold(text):
    """Lower case, accents off, long s, oe/ae, & as et, y as i, oi as ai, runs of white space as one space.
    Returns (folded, m): m[i] is the index in text of folded[i]."""
    out, m = [], []
    for i, c in enumerate(text):
        r = REP.get(c)
        if r is None:
            r = ''.join(x for x in unicodedata.normalize('NFD', c.lower()) if not unicodedata.combining(x))
        if r.isspace() or not r:
            if r and out and out[-1] != ' ': out.append(' '); m.append(i)
            continue
        for x in r: out.append(x); m.append(i)
    s = ''.join(out).replace('oi', 'ai')
    return s, m
def span(m, a, b):
    """Original [start, end) of folded [a, b)."""
    return [m[a], m[b - 1] + 1] if b > a else [m[a], m[a]]
