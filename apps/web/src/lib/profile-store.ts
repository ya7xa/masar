"use client";
import type { Profile } from "@masar/api-client";

/**
 * Guest answers and plan progress live only in this browser (PROMPT.md section 4, rule 6).
 * Versioned keys let us change the shape later without reading stale data.
 */
const PROFILE_KEY = "masar.profile.v1";
const DONE_KEY = "masar.plan.done.v1";

function read<T>(key: string, fallback: T): T {
  try {
    const raw = window.localStorage.getItem(key);
    return raw ? (JSON.parse(raw) as T) : fallback;
  } catch {
    return fallback;
  }
}

function write(key: string, value: unknown): void {
  try {
    window.localStorage.setItem(key, JSON.stringify(value));
  } catch {
    // Private mode or full storage: the app keeps working for this visit.
  }
}

export const profileStore = {
  get: (): Profile | null => read<Profile | null>(PROFILE_KEY, null),
  set: (p: Profile) => write(PROFILE_KEY, p),
  clear: () => {
    try {
      window.localStorage.removeItem(PROFILE_KEY);
      window.localStorage.removeItem(DONE_KEY);
    } catch {
      /* ignore */
    }
  },
  getDone: (): string[] => read<string[]>(DONE_KEY, []),
  setDone: (slugs: string[]) => write(DONE_KEY, slugs),
};
