"use client";
import type { Locale } from "@masar/api-client";
import { useLocale, useTranslations } from "next-intl";
import { useId, useState } from "react";
import { formatNumber, formatRial } from "@/lib/format";
import { Button, Card } from "./ui";

/** Pure maths, exported for tests. */
export function monthlyPayment(principal: number, annualRatePct: number, years: number): number {
  const n = Math.round(years * 12);
  if (principal <= 0 || n <= 0) return 0;
  const r = annualRatePct / 100 / 12;
  if (r === 0) return principal / n;
  return (principal * r) / (1 - Math.pow(1 + r, -n));
}

export function breakEvenUnits(fixed: number, price: number, variable: number): number | null {
  const margin = price - variable;
  if (margin <= 0) return null;
  return Math.ceil(fixed / margin);
}

function num(v: string): number {
  const n = Number(v.replace(/,/g, ""));
  return Number.isFinite(n) && n >= 0 ? n : 0;
}

function NumberField({ label, value, onChange }: { label: string; value: string; onChange: (v: string) => void }) {
  const id = useId();
  return (
    <div>
      <label htmlFor={id} className="block font-semibold">
        {label}
      </label>
      <input
        id={id}
        inputMode="decimal"
        dir="ltr"
        value={value}
        onChange={(e) => onChange(e.target.value.replace(/[^\d.,]/g, ""))}
        className="mt-1 min-h-11 w-full rounded-xl border-2 border-line bg-surface px-3 tabular"
      />
    </div>
  );
}

function Result({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-xl bg-primary-soft p-4">
      <dt className="text-sm text-muted">{label}</dt>
      <dd className="text-2xl font-bold text-primary tabular">{value}</dd>
    </div>
  );
}

export function LoanCalculator() {
  const locale = useLocale() as Locale;
  const t = useTranslations("tools.loan");
  const [amount, setAmount] = useState("20000");
  const [rate, setRate] = useState("5");
  const [years, setYears] = useState("5");
  const pay = monthlyPayment(num(amount), num(rate), num(years));
  const total = pay * Math.round(num(years) * 12);
  return (
    <Card id="loan">
      <h2 className="text-xl font-bold">{t("title")}</h2>
      <div className="mt-4 grid gap-4 sm:grid-cols-3">
        <NumberField label={t("amount")} value={amount} onChange={setAmount} />
        <NumberField label={t("rate")} value={rate} onChange={setRate} />
        <NumberField label={t("years")} value={years} onChange={setYears} />
      </div>
      <dl className="mt-5 grid gap-3 sm:grid-cols-3" aria-live="polite">
        <Result label={t("monthly")} value={formatRial(pay, locale)} />
        <Result label={t("total")} value={formatRial(total, locale)} />
        <Result label={t("cost")} value={formatRial(Math.max(0, total - num(amount)), locale)} />
      </dl>
      <p className="mt-4 text-sm text-muted">{t("formula")}</p>
    </Card>
  );
}

export function StartupCostCalculator() {
  const locale = useLocale() as Locale;
  const t = useTranslations("tools.startup");
  const defaults = t.raw("defaults") as string[];
  const [items, setItems] = useState(() => defaults.map((name, i) => ({ id: i, name, cost: "" })));
  const [buffer, setBuffer] = useState("15");
  const [nextId, setNextId] = useState(defaults.length);
  const subtotal = items.reduce((sum, it) => sum + num(it.cost), 0);
  const total = subtotal * (1 + num(buffer) / 100);

  return (
    <Card id="startup">
      <h2 className="text-xl font-bold">{t("title")}</h2>
      <table className="mt-4 w-full text-start">
        <thead>
          <tr className="text-sm text-muted">
            <th className="pb-2 text-start font-semibold">{t("item")}</th>
            <th className="pb-2 text-start font-semibold">{t("cost")}</th>
            <th className="pb-2">
              <span className="sr-only">{t("remove")}</span>
            </th>
          </tr>
        </thead>
        <tbody>
          {items.map((it) => (
            <tr key={it.id}>
              <td className="py-1 pe-2">
                <input
                  aria-label={t("item")}
                  value={it.name}
                  onChange={(e) => setItems(items.map((x) => (x.id === it.id ? { ...x, name: e.target.value } : x)))}
                  className="min-h-11 w-full rounded-lg border border-line bg-surface px-3"
                />
              </td>
              <td className="w-36 py-1 pe-2">
                <input
                  aria-label={`${t("cost")}: ${it.name}`}
                  inputMode="decimal"
                  dir="ltr"
                  value={it.cost}
                  onChange={(e) =>
                    setItems(items.map((x) => (x.id === it.id ? { ...x, cost: e.target.value.replace(/[^\d.,]/g, "") } : x)))
                  }
                  className="min-h-11 w-full rounded-lg border border-line bg-surface px-3 tabular"
                />
              </td>
              <td className="w-12 py-1">
                <button
                  type="button"
                  onClick={() => setItems(items.filter((x) => x.id !== it.id))}
                  className="inline-flex size-11 items-center justify-center rounded-full text-muted hover:bg-surface-2"
                >
                  <span aria-hidden="true">✕</span>
                  <span className="sr-only">
                    {t("remove")} {it.name}
                  </span>
                </button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
      <Button
        variant="ghost"
        className="mt-2"
        onClick={() => {
          setItems([...items, { id: nextId, name: "", cost: "" }]);
          setNextId(nextId + 1);
        }}
      >
        + {t("add")}
      </Button>
      <div className="mt-4 grid gap-4 sm:grid-cols-2 sm:items-end">
        <NumberField label={t("buffer")} value={buffer} onChange={setBuffer} />
        <dl aria-live="polite">
          <Result label={t("total")} value={formatRial(total, locale)} />
        </dl>
      </div>
      <p className="mt-4 text-sm text-muted">{t("formula")}</p>
    </Card>
  );
}

export function BreakEvenCalculator() {
  const locale = useLocale() as Locale;
  const t = useTranslations("tools.breakeven");
  const [fixed, setFixed] = useState("1500");
  const [price, setPrice] = useState("5");
  const [variable, setVariable] = useState("2");
  const units = breakEvenUnits(num(fixed), num(price), num(variable));
  return (
    <Card id="breakeven">
      <h2 className="text-xl font-bold">{t("title")}</h2>
      <div className="mt-4 grid gap-4 sm:grid-cols-3">
        <NumberField label={t("fixed")} value={fixed} onChange={setFixed} />
        <NumberField label={t("price")} value={price} onChange={setPrice} />
        <NumberField label={t("variable")} value={variable} onChange={setVariable} />
      </div>
      <div aria-live="polite" className="mt-5">
        {units == null ? (
          <p role="alert" className="rounded-xl bg-accent-soft p-4 text-accent">
            {t("impossible")}
          </p>
        ) : (
          <dl className="grid gap-3 sm:grid-cols-2">
            <Result label={t("units")} value={formatNumber(units, locale)} />
            <Result label={t("revenue")} value={formatRial(units * num(price), locale)} />
          </dl>
        )}
      </div>
      <p className="mt-4 text-sm text-muted">{t("formula")}</p>
    </Card>
  );
}
