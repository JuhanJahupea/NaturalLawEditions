# Convert Suárez's selections (TRV21) into the collection format (docs/FORMAT.md).
# Usage: python tools/convert_suarez_de_triplici_virtute_1621.py <data.json>
# data.json: python tools/transcription/suarez_data.py TRV21 <data.json>, from texts/suarez-de-triplici-virtute-1621/TRV21.json. The work is in tools/suarez_convert.py.
import sys
from suarez_convert import convert

TEXTS = [   # (siglum, text id, author, title, imprint, date, lang, layer): the texts of the reuse and divergence passes
]
convert('suarez-de-triplici-virtute-1621', 'TRV21', sys.argv[1], TEXTS, 'Suárez', 'Suárez, De triplici virtute 1621', 'Suárez')
