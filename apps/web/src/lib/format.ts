import type { Locale } from "@masar/api-client";

const BAISA_PER_RIAL = 1000;

function numberLocale(locale: Locale) {
  // Latin digits in both languages, as most Omani official sites use.
  return locale === "ar" ? "ar-OM-u-nu-latn" : "en-OM";
}

/** Money is stored as integer baisa. Display in rials with three decimals. */
export function formatBaisa(baisa: number, locale: Locale, compact = false): string {
  return formatRial(baisa / BAISA_PER_RIAL, locale, compact);
}

export function formatRial(rial: number, locale: Locale, compact = false): string {
  return new Intl.NumberFormat(numberLocale(locale), {
    style: "currency",
    currency: "OMR",
    minimumFractionDigits: compact ? 0 : 3,
    maximumFractionDigits: compact ? 0 : 3,
  }).format(rial);
}

export function formatNumber(n: number, locale: Locale, digits = 0): string {
  return new Intl.NumberFormat(numberLocale(locale), {
    maximumFractionDigits: digits,
    minimumFractionDigits: digits,
  }).format(n);
}

export function formatDate(iso: string, locale: Locale): string {
  return new Intl.DateTimeFormat(locale === "ar" ? "ar-OM-u-nu-latn" : "en-GB", {
    day: "numeric",
    month: "long",
    year: "numeric",
    timeZone: "Asia/Muscat",
  }).format(new Date(iso));
}

export function rialToBaisa(rial: number): number {
  return Math.round(rial * BAISA_PER_RIAL);
}
