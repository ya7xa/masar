"""Arabic text normalisation for search.

The same rules run in Python (queries) and in PostgreSQL (`masar_normalize`, created in the
first migration) so stored text and queries meet in the same form. A test checks that both
give identical output.
"""

import re
import unicodedata

_MARKS = "\u0610-\u061a\u064b-\u065f\u0670\u06d6-\u06ed\u0640"
_DIACRITICS = re.compile(f"[{_MARKS}]")
_FROM = "أإآٱىةؤئ٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹"
_TO = "اااايهوي01234567890123456789"
assert len(_FROM) == len(_TO)
_TRANSLATE = str.maketrans(_FROM, _TO)
_SPACES = re.compile(r"\s+")

SQL_FUNCTION = (
    "CREATE OR REPLACE FUNCTION masar_normalize(input text) RETURNS text\n"
    "LANGUAGE sql IMMUTABLE PARALLEL SAFE AS $$\n"
    "  SELECT btrim(regexp_replace(\n"
    "    translate(\n"
    "      regexp_replace(lower(normalize(coalesce(input, ''), NFKC)),\n"
    "        '[\\u0610-\\u061a\\u064b-\\u065f\\u0670\\u06d6-\\u06ed\\u0640]', '', 'g'),\n"
    f"      '{_FROM}',\n"
    f"      '{_TO}'\n"
    "    ),\n"
    "    '\\s+', ' ', 'g'))\n"
    "$$;"
)


def normalize(text: str | None) -> str:
    if not text:
        return ""
    t = unicodedata.normalize("NFKC", text).lower()
    t = _DIACRITICS.sub("", t)
    t = t.translate(_TRANSLATE)
    return _SPACES.sub(" ", t).strip()
