# ADR 0006: Arabic search with normalisation, full-text and trigrams in PostgreSQL

**Decision.** A `search_document` table, rebuilt on publish, with generated columns: `norm_title = masar_normalize(title)` and a weighted `tsvector` using the `simple` configuration over normalised text. Queries are normalised the same way (Python and SQL implementations are tested for identical output). Ranking combines full-text rank, prefix matching and trigram similarity.

**Normalisation:** alef forms (أ إ آ ٱ → ا), ى → ي, ة → ه, ؤ → و, ئ → ي, diacritics and tatweel removed, Arabic-Indic digits → 0-9, NFKC, lower case, spaces collapsed.

**Why not an Arabic stemmer?** Not reliably available across PostgreSQL builds, and light normalisation plus trigrams handled the misspellings we tested (رياده, بطاقه, ثقه, partial تمو). **Revisit** with real query logs.
