"use client";
import type { Locale, PlanPreview, PlanStep, Profile } from "@masar/api-client";
import { useLocale, useTranslations } from "next-intl";
import { useCallback, useEffect, useState } from "react";
import { Link } from "@/components/LocaleLink";
import { browserApi } from "@/lib/api-browser";
import { formatBaisa } from "@/lib/format";
import { profileStore } from "@/lib/profile-store";
import { OutcomeBadge } from "./OutcomeBadge";
import { SourceList, VerificationNotes } from "./SourceList";
import { Badge, Button, ButtonLink, Card } from "./ui";

type State =
  | { kind: "loading" }
  | { kind: "empty" }
  | { kind: "error" }
  | { kind: "ready"; plan: PlanPreview };

export function PlanView() {
  const locale = useLocale() as Locale;
  const t = useTranslations("plan");
  const c = useTranslations("common");
  const f = useTranslations("funding");
  const [state, setState] = useState<State>({ kind: "loading" });
  const [done, setDone] = useState<string[]>([]);

  const load = useCallback(async () => {
    const profile: Profile | null = profileStore.get();
    if (!profile) {
      setState({ kind: "empty" });
      return;
    }
    setState({ kind: "loading" });
    const { data, error } = await browserApi(locale).POST("/api/v1/assessments", { body: profile });
    setState(error || !data ? { kind: "error" } : { kind: "ready", plan: data });
  }, [locale]);

  useEffect(() => {
    // eslint-disable-next-line react-hooks/set-state-in-effect -- reading browser-only storage after hydration
    setDone(profileStore.getDone());
    void load();
  }, [load]);

  function toggle(slug: string) {
    const next = done.includes(slug) ? done.filter((s) => s !== slug) : [...done, slug];
    setDone(next);
    profileStore.setDone(next);
  }

  if (state.kind === "loading") {
    return (
      <p aria-busy="true" className="text-muted">
        {c("loading")}
      </p>
    );
  }
  if (state.kind === "empty") {
    return (
      <Card className="text-center">
        <p className="text-lg">{t("empty")}</p>
        <ButtonLink href="/start" className="mt-5">
          {t("emptyCta")}
        </ButtonLink>
      </Card>
    );
  }
  if (state.kind === "error") {
    return (
      <Card role="alert" className="text-center">
        <p>{c("error")}</p>
        <Button className="mt-4" onClick={() => void load()}>
          {c("tryAgain")}
        </Button>
      </Card>
    );
  }

  const { plan } = state;
  const doneCount = plan.steps.filter((s) => done.includes(s.slug)).length;

  return (
    <div className="grid gap-10 lg:grid-cols-[2fr_1fr]">
      <section aria-labelledby="steps-title">
        <div className="no-print flex flex-wrap items-center gap-3">
          <ButtonLink href="/start" variant="secondary">
            {t("editAnswers")}
          </ButtonLink>
          <Button variant="secondary" onClick={() => window.print()}>
            {t("print")}
          </Button>
        </div>
        <h2 id="steps-title" className="mt-6 text-lg font-semibold text-muted">
          {t("lead", { count: plan.steps.length })}
        </h2>
        <div className="mt-3">
          <progress className="masar-progress" value={doneCount} max={plan.steps.length} aria-label={t("progress", { done: doneCount, total: plan.steps.length })} />
          <p className="mt-1 text-sm text-muted" aria-live="polite">
            {t("progress", { done: doneCount, total: plan.steps.length })}
          </p>
        </div>
        <ol className="mt-6 space-y-4">
          {plan.steps.map((step) => (
            <StepCard key={step.slug} step={step} locale={locale} done={done.includes(step.slug)} onToggle={() => toggle(step.slug)} />
          ))}
        </ol>
        <p className="mt-6 text-sm text-muted">🔒 {t("privacy")}</p>
      </section>

      <aside aria-labelledby="funding-title" className="lg:sticky lg:top-28 lg:self-start">
        <Card>
          <h2 id="funding-title" className="text-xl font-bold">
            {t("fundingTitle")}
          </h2>
          <p className="mt-1 text-sm text-muted">{t("fundingLead")}</p>
          {plan.funding.length ? (
            <ul className="mt-4 divide-y divide-line">
              {plan.funding.map((f) => (
                <li key={f.slug} className="flex items-start justify-between gap-3 py-3">
                  <Link href={`/funding/${f.slug}`} className="font-medium text-primary hover:underline">
                    {f.name}
                  </Link>
                  <OutcomeBadge outcome={f.outcome} />
                </li>
              ))}
            </ul>
          ) : (
            <p className="mt-4">{t("fundingNone")}</p>
          )}
          <ButtonLink href="/funding" variant="secondary" className="no-print mt-4 w-full">
            {t("seeAllFunding")}
          </ButtonLink>
          {plan.profile.funding_need_baisa ? (
            <p className="mt-3 text-sm text-muted">
              {f("amountLabel")}: <span className="tabular">{formatBaisa(plan.profile.funding_need_baisa, locale)}</span>
            </p>
          ) : null}
        </Card>
      </aside>
    </div>
  );
}

function StepCard({ step, locale, done, onToggle }: { step: PlanStep; locale: Locale; done: boolean; onToggle: () => void }) {
  const t = useTranslations("plan");
  const c = useTranslations("common");
  const checkboxId = `done-${step.slug}`;
  return (
    <li>
      <Card className={done ? "opacity-75" : undefined}>
        <div className="flex items-start gap-4">
          <span className="flex size-9 shrink-0 items-center justify-center rounded-full bg-primary text-on-primary font-bold tabular" aria-hidden="true">
            {step.position}
          </span>
          <div className="min-w-0 flex-1">
            <div className="flex flex-wrap items-center gap-2">
              <Badge tone="accent">{t(`stages.${step.stage as "plan" | "launch" | "manage" | "grow"}`)}</Badge>
              {step.organisation ? <span className="text-sm text-muted">{step.organisation.name}</span> : null}
            </div>
            <h3 className={`mt-2 text-xl font-bold ${done ? "line-through decoration-2" : ""}`}>{step.title}</h3>
            <p className="mt-1 text-ink">{step.purpose}</p>

            <details className="group mt-3">
              <summary className="cursor-pointer font-semibold text-primary">{t("how")}</summary>
              <div className="mt-3 space-y-3">
                <p>{step.how}</p>
                {step.documents.length ? (
                  <div>
                    <h4 className="font-semibold">{t("documents")}</h4>
                    <ul className="mt-1 list-disc ps-6">
                      {step.documents.map((d) => (
                        <li key={d}>{d}</li>
                      ))}
                    </ul>
                  </div>
                ) : null}
                {step.cost_baisa != null ? (
                  <p>
                    <span className="font-semibold">{t("cost")}: </span>
                    <span className="tabular">{formatBaisa(step.cost_baisa, locale)}</span>
                  </p>
                ) : null}
                {step.duration_days != null ? (
                  <p>
                    <span className="font-semibold">{t("duration")}: </span>
                    {t("days", { count: step.duration_days })}
                  </p>
                ) : null}
                <SourceList sources={step.sources} locale={locale} />
              </div>
            </details>

            <div className="mt-4 flex flex-wrap items-center gap-3">
              {step.slug === "explore-funding" ? (
                <ButtonLink href="/funding" className="no-print">
                  {t("openFunding")}
                </ButtonLink>
              ) : step.official_url ? (
                <a
                  href={step.official_url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="inline-flex min-h-11 items-center gap-2 rounded-full bg-primary px-5 font-semibold text-on-primary hover:bg-primary-hover"
                >
                  {c("officialService")}
                  <span aria-hidden="true" className="rtl:-scale-x-100">↗</span>
                  <span className="sr-only">{c("opensNewTab")}</span>
                </a>
              ) : null}
              <label htmlFor={checkboxId} className="no-print inline-flex min-h-11 cursor-pointer items-center gap-2 rounded-full border border-line px-4">
                <input id={checkboxId} type="checkbox" checked={done} onChange={onToggle} className="size-5 accent-[var(--primary)]" />
                {done ? t("done") : t("markDone")}
              </label>
            </div>
            <VerificationNotes notes={step.needs_verification} lastVerified={step.last_verified_at} locale={locale} />
          </div>
        </div>
      </Card>
    </li>
  );
}

