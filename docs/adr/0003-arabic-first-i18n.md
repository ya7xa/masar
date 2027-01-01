# ADR 0003: Arabic first, locale in the URL

**Decision.** `/ar` is the default and `/en` the alternative (next-intl, `localePrefix: always`). `<html lang dir>` is set per locale. Layout uses logical properties only (`ms-`, `pe-`, `start-`, `text-start`); only directional icons mirror (`rtl:-scale-x-100`). Messages use ICU plurals, including Arabic dual and few/many forms. Strings are never concatenated. Amounts use Latin digits in both languages (`ar-OM-u-nu-latn`), as Omani official sites commonly do. One self-hosted family with real Arabic support: IBM Plex Sans Arabic (from npm, no font CDN).

**API.** Content tables have one translation row per locale; the API picks the locale from `?locale=` or `Accept-Language`, defaulting to Arabic. Error messages (RFC 9457) are translated too.
