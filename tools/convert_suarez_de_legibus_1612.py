# Convert Suárez's selections (LEG12) into the collection format (docs/FORMAT.md).
# Usage: python tools/convert_suarez_de_legibus_1612.py <data.json>
# data.json: python tools/transcription/suarez_data.py LEG12 <data.json>, from texts/suarez-de-legibus-1612/LEG12.json. The work is in tools/suarez_convert.py.
import sys
from suarez_convert import convert

TEXTS = [   # (siglum, text id, author, title, imprint, date, lang, layer): the texts of the reuse and divergence passes
]
convert('suarez-de-legibus-1612', 'LEG12', sys.argv[1], TEXTS, 'Suárez', 'Suárez, De legibus 1612', 'Suárez')
