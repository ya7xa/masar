"use client";
import { useParams } from "next/navigation";

// Kept free of the i18n client library so that every page stays light.
const TEXT = {
  ar: { error: "حدث خطأ. يرجى المحاولة مرة أخرى.", retry: "حاول مجدداً" },
  en: { error: "Something went wrong. Please try again.", retry: "Try again" },
} as const;

export default function ErrorPage({ reset }: { error: Error; reset: () => void }) {
  const { locale } = useParams<{ locale: string }>();
  const t = TEXT[locale === "en" ? "en" : "ar"];
  return (
    <div className="mx-auto w-full max-w-6xl px-4 py-20 text-center sm:px-6">
      <p role="alert" className="text-lg">
        {t.error}
      </p>
      <button
        type="button"
        onClick={reset}
        className="mt-6 inline-flex min-h-11 items-center rounded-full bg-primary px-5 font-semibold text-on-primary"
      >
        {t.retry}
      </button>
    </div>
  );
}
