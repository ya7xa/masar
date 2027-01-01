"use client";
import { masarClient, type Locale } from "@masar/api-client";

/** Browser-side API client. Same origin: Next.js forwards /api/v1 to the API. */
export function browserApi(locale: Locale) {
  const base = typeof window === "undefined" ? "" : window.location.origin;
  return masarClient(base, locale);
}
