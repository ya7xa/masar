"use client";
import type { Profile, RefItem } from "@masar/api-client";
import { useTranslations } from "next-intl";
import { type ReactNode, useEffect, useId, useRef, useState } from "react";
import { useRouter } from "@/i18n/navigation";
import { rialToBaisa } from "@/lib/format";
import { profileStore } from "@/lib/profile-store";
import { Button } from "./ui";

type Choice = { value: string; label: string };
type Question =
  | { id: "stage" | "owner_status"; kind: "choice"; options: string[] }
  | { id: "has_cr" | "has_riyada_card" | "full_time"; kind: "yesno" }
  | { id: "governorate" | "sector"; kind: "select" }
  | { id: "funding"; kind: "funding" };

const PURPOSES = ["none", "start", "working_capital", "equipment", "expansion", "contract", "export"] as const;

const ALL: Question[] = [
  { id: "stage", kind: "choice", options: ["idea", "starting", "operating", "growing"] },
  { id: "owner_status", kind: "choice", options: ["omani", "resident", "foreign_investor"] },
  { id: "governorate", kind: "select" },
  { id: "sector", kind: "select" },
  { id: "has_cr", kind: "yesno" },
  { id: "has_riyada_card", kind: "yesno" },
  { id: "full_time", kind: "yesno" },
  { id: "funding", kind: "funding" },
];

function visible(answers: Profile): Question[] {
  // The Riyada card is not for foreign investors, so we do not ask them.
  return ALL.filter(
    (q) => !(answers.owner_status === "foreign_investor" && (q.id === "has_riyada_card" || q.id === "full_time")),
  );
}

export function Wizard({ governorates, sectors }: { governorates: RefItem[]; sectors: RefItem[] }) {
  const t = useTranslations("start");
  const c = useTranslations("common");
  const router = useRouter();
  const [answers, setAnswers] = useState<Profile>({});
  const [amount, setAmount] = useState("");
  const [index, setIndex] = useState(0);
  const headingRef = useRef<HTMLHeadingElement>(null);
  const firstRender = useRef(true);
  const baseId = useId();

  useEffect(() => {
    const saved = profileStore.get();
    if (saved) {
      // eslint-disable-next-line react-hooks/set-state-in-effect -- restoring browser-only state after hydration
      setAnswers(saved);
      if (saved.funding_need_baisa) setAmount(String(saved.funding_need_baisa / 1000));
    }
  }, []);

  useEffect(() => {
    if (firstRender.current) {
      firstRender.current = false;
      return;
    }
    headingRef.current?.focus();
  }, [index]);

  const questions = visible(answers);
  const q = questions[Math.min(index, questions.length - 1)]!;
  const total = questions.length;
  const isLast = index >= total - 1;

  function update(patch: Partial<Profile>) {
    const next = { ...answers, ...patch };
    setAnswers(next);
    profileStore.set(next);
  }

  function finish() {
    const rial = Number(amount.replace(/,/g, ""));
    const final: Profile = {
      ...answers,
      funding_need_baisa: amount && Number.isFinite(rial) && rial > 0 ? rialToBaisa(rial) : null,
    };
    profileStore.set(final);
    router.push("/plan");
  }

  function next() {
    if (isLast) finish();
    else setIndex((i) => i + 1);
  }

  function skip() {
    if (q.kind === "funding") update({ funding_purpose: null, funding_need_baisa: null });
    else update({ [q.id]: null } as Partial<Profile>);
    next();
  }

  const label = t(`q.${q.id}.label`);
  const why = t(`q.${q.id}.why`);

  function radios(name: string, choices: Choice[], current: unknown, onPick: (v: string) => void) {
    return (
      <div className="mt-6 grid gap-3 sm:grid-cols-2">
        {choices.map((ch) => {
          const id = `${baseId}-${name}-${ch.value}`;
          const checked = String(current) === ch.value;
          return (
            <label
              key={ch.value}
              htmlFor={id}
              className={`flex min-h-14 cursor-pointer items-center gap-3 rounded-xl border-2 bg-surface px-4 py-3 text-lg font-medium transition-colors ${
                checked ? "border-primary bg-primary-soft" : "border-line hover:border-primary/60"
              }`}
            >
              <input
                id={id}
                type="radio"
                name={name}
                value={ch.value}
                checked={checked}
                onChange={() => onPick(ch.value)}
                className="size-5 accent-[var(--primary)]"
              />
              {ch.label}
            </label>
          );
        })}
      </div>
    );
  }

  let body: ReactNode = null;
  if (q.kind === "choice") {
    body = radios(
      q.id,
      q.options.map((o) => ({ value: o, label: t(`q.${q.id}.${o}`) })),
      answers[q.id],
      (v) => update({ [q.id]: v } as Partial<Profile>),
    );
  } else if (q.kind === "yesno") {
    body = radios(
      q.id,
      [
        { value: "true", label: t("yes") },
        { value: "false", label: t("no") },
      ],
      answers[q.id],
      (v) => update({ [q.id]: v === "true" } as Partial<Profile>),
    );
  } else if (q.kind === "select") {
    const items = q.id === "governorate" ? governorates : sectors;
    const id = `${baseId}-${q.id}`;
    body = (
      <div className="mt-6">
        <label htmlFor={id} className="sr-only">
          {label}
        </label>
        <select
          id={id}
          value={(answers[q.id] as string | null | undefined) ?? ""}
          onChange={(e) => update({ [q.id]: e.target.value || null } as Partial<Profile>)}
          className="min-h-14 w-full rounded-xl border-2 border-line bg-surface px-4 text-lg"
        >
          <option value="">{t(`q.${q.id}.placeholder`)}</option>
          {items.map((it) => (
            <option key={it.code} value={it.code}>
              {it.name}
            </option>
          ))}
        </select>
      </div>
    );
  } else {
    const amountId = `${baseId}-amount`;
    body = (
      <>
        <p className="mt-6 font-semibold">{t("q.funding.purpose")}</p>
        {radios(
          "funding_purpose",
          PURPOSES.map((p) => ({ value: p, label: t(`q.funding.purposes.${p}`) })),
          answers.funding_purpose,
          (v) => update({ funding_purpose: v as Profile["funding_purpose"] }),
        )}
        {answers.funding_purpose && answers.funding_purpose !== "none" ? (
          <div className="mt-6">
            <label htmlFor={amountId} className="block font-semibold">
              {t("q.funding.amount")}
            </label>
            <p id={`${amountId}-hint`} className="text-sm text-muted">
              {t("q.funding.amountHint")}
            </p>
            <input
              id={amountId}
              inputMode="decimal"
              dir="ltr"
              value={amount}
              onChange={(e) => setAmount(e.target.value.replace(/[^\d.,]/g, ""))}
              aria-describedby={`${amountId}-hint`}
              className="mt-2 min-h-12 w-full max-w-xs rounded-xl border-2 border-line bg-surface px-4 text-lg tabular"
            />
          </div>
        ) : null}
      </>
    );
  }

  return (
    <div className="mx-auto max-w-2xl">
      <div className="no-print">
        <p className="text-sm font-medium text-muted" id={`${baseId}-progress`}>
          {t("progress", { current: index + 1, total })}
        </p>
        <progress
          className="masar-progress mt-2"
          value={index + 1}
          max={total}
          aria-labelledby={`${baseId}-progress`}
        />
      </div>

      <fieldset className="mt-8">
        <legend className="contents">
          <h2 ref={headingRef} tabIndex={-1} className="text-2xl font-bold outline-none sm:text-3xl">
            {label}
          </h2>
        </legend>
        <details className="mt-3 text-muted">
          <summary className="cursor-pointer font-medium text-primary">{t("why")}</summary>
          <p className="mt-2">{why}</p>
        </details>
        {body}
      </fieldset>

      <div className="mt-10 flex flex-wrap items-center gap-3">
        {index > 0 ? (
          <Button variant="secondary" onClick={() => setIndex((i) => i - 1)}>
            <span aria-hidden="true" className="rtl:-scale-x-100">←</span>
            {c("back")}
          </Button>
        ) : null}
        <Button onClick={next}>
          {isLast ? t("finish") : c("next")}
          <span aria-hidden="true" className="rtl:-scale-x-100">→</span>
        </Button>
        <Button variant="ghost" onClick={skip} className="ms-auto">
          {c("skip")}
        </Button>
      </div>
      <p className="mt-8 text-sm text-muted">🔒 {t("privacy")}</p>
    </div>
  );
}
