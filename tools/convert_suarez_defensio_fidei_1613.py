# Convert Suárez's selections (DFI13) into the collection format (docs/FORMAT.md).
# Usage: python tools/convert_suarez_defensio_fidei_1613.py <data.json>
# data.json: python tools/transcription/suarez_data.py DFI13 <data.json>, from texts/suarez-defensio-fidei-1613/DFI13.json. The work is in tools/suarez_convert.py.
import sys
from suarez_convert import convert

TEXTS = [   # (siglum, text id, author, title, imprint, date, lang, layer): the texts of the reuse and divergence passes
]
convert('suarez-defensio-fidei-1613', 'DFI13', sys.argv[1], TEXTS, 'Suárez', 'Suárez, Defensio fidei 1613', 'Suárez')
