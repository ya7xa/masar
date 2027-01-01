import "server-only";
import { masarClient, type Locale } from "@masar/api-client";

/** Server-side API client. Talks to the API container directly over the private network. */
export function serverApi(locale: Locale) {
  const base = process.env.API_INTERNAL_URL ?? "http://localhost:8000";
  return masarClient(base, locale, { cache: "no-store" } as RequestInit);
}
