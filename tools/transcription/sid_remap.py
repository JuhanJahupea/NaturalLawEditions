# sid_remap.py: offsets in the text of Sidney's Discourses as the readers of stop 1 saw it (work/sidney/text_stop1.json, the text
# before the keying slips and gaps of tools/transcription/sid_fixes.py) -> offsets in editions/sidney-discourses-1698/text.json.
# Used by sid_gloss_prep.py merge, sid_reuse.py write, sid_div.py write and sid_cite.py write.
import os, json, difflib
from paths import ROOT, WORK
OLD = {u['id']: u for u in json.load(open(os.path.join(WORK, 'sidney', 'text_stop1.json')))['units']}
NEW = {u['id']: u for u in json.load(open(os.path.join(ROOT, 'editions', 'sidney-discourses-1698', 'text.json')))['units']}
_ops = {}


def part_text(u, part):
    return u['text'] if part == 't' else u['notes'][int(part[1:])]['text']


def ops(uid, part):
    k = (uid, part)
    if k not in _ops:
        a, b = part_text(OLD[uid], part), part_text(NEW[uid], part)
        _ops[k] = None if a == b else difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes()
    return _ops[k]


def remap(uid, part, a, b):
    """The new offsets of the old stretch [a, b) of a part."""
    o = ops(uid, part)
    if o is None: return a, b

    def one(x, end):
        for tag, i1, i2, j1, j2 in o:
            if (i1 <= x < i2) if not end else (i1 < x <= i2):
                if tag == 'equal': return j1 + (x - i1)
                return j2 if end else j1
        return j2 if o else x
    return one(a, False), one(b, True)


def widen(t, a, b):
    """The stretch grown to whole words."""
    while a > 0 and t[a - 1].isalnum() and t[a].isalnum(): a -= 1
    while b < len(t) and t[b].isalnum() and t[b - 1].isalnum(): b += 1
    return a, b
