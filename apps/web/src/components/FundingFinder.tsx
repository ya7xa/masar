"use client";
import type { Locale, MatchFilters, Profile, ProgrammeMatch } from "@masar/api-client";
import { useLocale, useTranslations } from "next-intl";
import { useEffect, useId, useMemo, useState } from "react";
import { Link } from "@/components/LocaleLink";
import { browserApi } from "@/lib/api-browser";
import { formatBaisa, rialToBaisa } from "@/lib/format";
import { profileStore } from "@/lib/profile-store";
import { OutcomeBadge } from "./OutcomeBadge";
import { Badge, Button, Card } from "./ui";

const KINDS = ["loan", "grant", "equity", "guarantee", "insurance", "crowdfunding", "support"] as const;
const PURPOSES = ["start", "working_capital", "equipment", "expansion", "contract", "export"] as const;

export function FundingFinder() {
  const locale = useLocale() as Locale;
  const t = useTranslations("funding");
  const k = useTranslations("kinds");
  const s = useTranslations("start");
  const c = useTranslations("common");
  const id = useId();

  const [profile, setProfile] = useState<Profile | null>(null);
  const [kind, setKind] = useState("");
  const [purpose, setPurpose] = useState("");
  const [amount, setAmount] = useState("");
  const [islamicOnly, setIslamicOnly] = useState(false);
  const [hideUnlikely, setHideUnlikely] = useState(false);
  const [results, setResults] = useState<ProgrammeMatch[] | null>(null);
  const [failed, setFailed] = useState(false);

  useEffect(() => {
    const p = profileStore.get();
    if (p) {
      // eslint-disable-next-line react-hooks/set-state-in-effect -- restoring browser-only state after hydration
      setProfile(p);
      if (p.funding_need_baisa) setAmount(String(p.funding_need_baisa / 1000));
      if (p.funding_purpose && p.funding_purpose !== "none") setPurpose(p.funding_purpose);
    }
  }, []);

  const body = useMemo(() => {
    const rial = Number(amount.replace(/,/g, ""));
    const filters: MatchFilters = {
      kinds: kind ? [kind] : [],
      purpose: purpose || null,
      islamic_only: islamicOnly,
      include_unlikely: !hideUnlikely,
    };
    return {
      profile: {
        ...(profile ?? {}),
        funding_need_baisa: amount && Number.isFinite(rial) && rial > 0 ? rialToBaisa(rial) : null,
        funding_purpose: (purpose || profile?.funding_purpose || null) as Profile["funding_purpose"],
      },
      filters,
    };
  }, [profile, kind, purpose, amount, islamicOnly, hideUnlikely]);

  useEffect(() => {
    let cancelled = false;
    const timer = setTimeout(async () => {
      const { data, error } = await browserApi(locale).POST("/api/v1/funding/matches", { body });
      if (cancelled) return;
      setFailed(Boolean(error));
      setResults(data ?? []);
    }, 250);
    return () => {
      cancelled = true;
      clearTimeout(timer);
    };
  }, [body, locale]);

  function clear() {
    setKind("");
    setPurpose("");
    setIslamicOnly(false);
    setHideUnlikely(false);
  }

  const field = "min-h-11 w-full rounded-xl border-2 border-line bg-surface px-3";

  return (
    <div className="grid gap-8 lg:grid-cols-[1fr_2.5fr]">
      <aside aria-labelledby={`${id}-filters`}>
        <Card className="lg:sticky lg:top-28">
          <h2 id={`${id}-filters`} className="text-lg font-bold">
            {t("filters")}
          </h2>
          <p className="mt-1 text-sm text-muted">{profile ? t("usingAnswers") : t("noAnswers")}</p>
          {!profile ? (
            <Link href="/start" className="mt-1 inline-block text-sm font-semibold text-primary underline">
              {s("title")}
            </Link>
          ) : null}
          <div className="mt-5 space-y-4">
            <div>
              <label htmlFor={`${id}-kind`} className="block font-semibold">
                {t("kind")}
              </label>
              <select id={`${id}-kind`} value={kind} onChange={(e) => setKind(e.target.value)} className={`mt-1 ${field}`}>
                <option value="">{t("allKinds")}</option>
                {KINDS.map((x) => (
                  <option key={x} value={x}>
                    {k(x)}
                  </option>
                ))}
              </select>
            </div>
            <div>
              <label htmlFor={`${id}-purpose`} className="block font-semibold">
                {t("purpose")}
              </label>
              <select id={`${id}-purpose`} value={purpose} onChange={(e) => setPurpose(e.target.value)} className={`mt-1 ${field}`}>
                <option value="">{t("anyPurpose")}</option>
                {PURPOSES.map((x) => (
                  <option key={x} value={x}>
                    {s(`q.funding.purposes.${x}`)}
                  </option>
                ))}
              </select>
            </div>
            <div>
              <label htmlFor={`${id}-amount`} className="block font-semibold">
                {t("amount")}
              </label>
              <input
                id={`${id}-amount`}
                inputMode="decimal"
                dir="ltr"
                value={amount}
                onChange={(e) => setAmount(e.target.value.replace(/[^\d.,]/g, ""))}
                className={`mt-1 tabular ${field}`}
              />
            </div>
            <label className="flex min-h-11 cursor-pointer items-center gap-3">
              <input type="checkbox" checked={islamicOnly} onChange={(e) => setIslamicOnly(e.target.checked)} className="size-5 accent-[var(--primary)]" />
              {t("islamicOnly")}
            </label>
            <label className="flex min-h-11 cursor-pointer items-center gap-3">
              <input type="checkbox" checked={hideUnlikely} onChange={(e) => setHideUnlikely(e.target.checked)} className="size-5 accent-[var(--primary)]" />
              {t("hideUnlikely")}
            </label>
            <Button variant="ghost" onClick={clear} className="w-full">
              {t("clearFilters")}
            </Button>
          </div>
        </Card>
      </aside>

      <section aria-live="polite" aria-busy={results === null}>
        {failed ? (
          <Card role="alert">{c("error")}</Card>
        ) : results === null ? (
          <p className="text-muted">{c("loading")}</p>
        ) : (
          <>
            <p className="font-semibold text-muted">{t("results", { count: results.length })}</p>
            <dl className="mt-3 grid gap-2 text-sm sm:grid-cols-3">
              {(["likely", "possible", "unlikely"] as const).map((o) => (
                <div key={o} className="flex items-start gap-2">
                  <dt>
                    <OutcomeBadge outcome={o} />
                  </dt>
                  <dd className="text-muted">{t(`outcomeHelp.${o}`)}</dd>
                </div>
              ))}
            </dl>
            {results.length === 0 ? (
              <Card className="mt-6 text-center">
                <p>{t("noResults")}</p>
                <Button variant="secondary" className="mt-4" onClick={clear}>
                  {t("clearFilters")}
                </Button>
              </Card>
            ) : (
              <ul className="mt-6 space-y-4">
                {results.map((m) => (
                  <MatchCard key={m.programme.slug} match={m} locale={locale} />
                ))}
              </ul>
            )}
          </>
        )}
      </section>
    </div>
  );
}

function MatchCard({ match, locale }: { match: ProgrammeMatch; locale: Locale }) {
  const t = useTranslations("funding");
  const k = useTranslations("kinds");
  const c = useTranslations("common");
  const p = match.programme;
  const amount =
    p.max_amount_baisa != null && p.min_amount_baisa != null
      ? t("range", { min: formatBaisa(p.min_amount_baisa, locale, true), max: formatBaisa(p.max_amount_baisa, locale, true) })
      : p.max_amount_baisa != null
        ? t("upTo", { amount: formatBaisa(p.max_amount_baisa, locale, true) })
        : null;

  const groups = [
    { key: "failed", items: match.failed, icon: "✕", cls: "text-accent" },
    { key: "missing", items: match.missing, icon: "?", cls: "text-possible" },
    { key: "passed", items: match.passed, icon: "✓", cls: "text-likely" },
  ] as const;

  return (
    <li data-testid="match">
      <Card>
        <div className="flex flex-wrap items-start justify-between gap-3">
          <div>
            <div className="flex flex-wrap items-center gap-2">
              <Badge>{k(p.kind as (typeof KINDS)[number])}</Badge>
              {p.islamic_option ? <Badge tone="primary">{t("islamic")}</Badge> : null}
              {amount ? <span className="text-sm font-semibold tabular">{amount}</span> : null}
            </div>
            <h3 className="mt-2 text-xl font-bold">
              <Link href={`/funding/${p.slug}`} className="hover:text-primary hover:underline">
                {p.name}
              </Link>
            </h3>
            <p className="text-sm text-muted">{c("decidedBy", { name: match.decided_by })}</p>
          </div>
          <OutcomeBadge outcome={match.outcome} />
        </div>
        <p className="mt-3">{p.summary}</p>

        {groups.some((g) => g.items.length) ? (
          <div className="mt-4 grid gap-4 sm:grid-cols-2">
            {groups.map((g) =>
              g.items.length ? (
                <div key={g.key}>
                  <h4 className="text-sm font-semibold text-muted">{t(g.key)}</h4>
                  <ul className="mt-1 space-y-1 text-sm">
                    {g.items.map((it, i) => (
                      <li key={`${it.field}-${i}`} className="flex gap-2">
                        <span aria-hidden="true" className={`font-bold ${g.cls}`}>
                          {g.icon}
                        </span>
                        {it.explanation}
                      </li>
                    ))}
                  </ul>
                </div>
              ) : null,
            )}
          </div>
        ) : null}

        {match.notes.length ? (
          <ul className="mt-4 space-y-1 rounded-xl bg-possible-bg p-3 text-sm text-ink">
            {match.notes.map((n) => (
              <li key={n}>⚠ {n}</li>
            ))}
          </ul>
        ) : null}
        <Link href={`/funding/${p.slug}`} className="mt-4 inline-flex min-h-11 items-center font-semibold text-primary hover:underline">
          {t("details")}
          <span aria-hidden="true" className="ms-1 rtl:-scale-x-100">→</span>
        </Link>
      </Card>
    </li>
  );
}
