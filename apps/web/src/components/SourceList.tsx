import type { Locale, Source } from "@masar/api-client";
import { useTranslations } from "next-intl";
import { formatDate } from "@/lib/format";
import { Badge, ExternalLink } from "./ui";

export function SourceList({ sources, locale }: { sources: Source[]; locale: Locale }) {
  const t = useTranslations("common");
  if (!sources.length) return null;
  return (
    <div className="mt-4">
      <h3 className="text-sm font-semibold text-muted">{t("sources")}</h3>
      <ul className="mt-2 space-y-1.5 text-sm">
        {sources.map((s) => (
          <li key={s.url} className="flex flex-wrap items-center gap-x-2 gap-y-1">
            <ExternalLink href={s.url} className="text-primary">
              {s.publisher}: {s.title}
            </ExternalLink>
            {s.is_official ? <Badge tone="primary">{t("officialSource")}</Badge> : null}
            <span className="text-muted">· {t("accessed", { date: formatDate(s.accessed_on, locale) })}</span>
          </li>
        ))}
      </ul>
    </div>
  );
}

export function VerificationNotes({ notes, lastVerified, locale }: { notes: string[]; lastVerified?: string | null; locale: Locale }) {
  const t = useTranslations("common");
  return (
    <div className="mt-3 flex flex-wrap items-center gap-2 text-sm">
      {lastVerified ? <span className="text-muted">{t("lastVerified", { date: formatDate(lastVerified, locale) })}</span> : null}
      {notes.length ? (
        <details className="group">
          <summary className="cursor-pointer list-none">
            <Badge tone="possible">⚠ {t("needsVerification")}</Badge>
          </summary>
          {/* Verification notes are written by editors in English for the review queue. */}
          <ul lang="en" dir="ltr" className="mt-2 list-disc ps-6 text-muted">
            {notes.map((n) => (
              <li key={n}>{n}</li>
            ))}
          </ul>
        </details>
      ) : null}
    </div>
  );
}
