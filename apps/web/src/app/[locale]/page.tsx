import { getTranslations, setRequestLocale } from "next-intl/server";
import { Link } from "@/components/LocaleLink";
import { ButtonLink, Container } from "@/components/ui";

const ROUTES = [
  { key: "start", href: "/start", icon: "M5 19V5l7 4 7-4v14" },
  { key: "fund", href: "/funding", icon: "M4 7h16v10H4zM8 12h.01M16 12h.01M12 10a2 2 0 1 0 0 4 2 2 0 0 0 0-4" },
  { key: "manage", href: "/guide", icon: "M5 4h10l4 4v12H5zM9 12h6M9 16h6" },
  { key: "help", href: "/help", icon: "M12 21s-7-6.2-7-11a7 7 0 0 1 14 0c0 4.8-7 11-7 11zM12 8v4M12 15h.01" },
] as const;

export default async function Home({ params }: { params: Promise<{ locale: string }> }) {
  const { locale } = await params;
  setRequestLocale(locale);
  const t = await getTranslations("home");
  const c = await getTranslations("common");

  return (
    <>
      <section className="relative overflow-hidden border-b border-line pattern-bg">
        <Container className="grid gap-10 py-14 sm:py-20 lg:grid-cols-[3fr_2fr] lg:items-center">
          <div>
            <p className="text-sm font-semibold tracking-wide text-accent">{c("tagline")}</p>
            <h1 className="mt-3 text-4xl font-bold leading-tight tracking-tight text-ink sm:text-5xl">
              {t("title")}
            </h1>
            <p className="mt-5 max-w-xl text-lg text-muted">{t("lead")}</p>
            <div className="mt-8 flex flex-wrap items-center gap-4">
              <ButtonLink href="/start" className="px-7 py-3.5 text-lg">
                {t("cta")}
                <span aria-hidden="true" className="rtl:-scale-x-100">→</span>
              </ButtonLink>
              <span className="text-sm text-muted">{t("ctaNote")}</span>
            </div>
          </div>
          <ol className="rounded-card border border-line bg-surface p-6 shadow-sm" aria-label={t("howTitle")}>
            {(["one", "two", "three"] as const).map((k, i) => (
              <li key={k} className="flex gap-4 py-3 first:pt-0 last:pb-0">
                <span className="flex size-9 shrink-0 items-center justify-center rounded-full bg-primary-soft font-bold text-primary">
                  {i + 1}
                </span>
                <div>
                  <p className="font-semibold">{t(`how.${k}.title`)}</p>
                  <p className="text-sm text-muted">{t(`how.${k}.body`)}</p>
                </div>
              </li>
            ))}
          </ol>
        </Container>
      </section>

      <Container className="py-14">
        <ul className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {ROUTES.map((r) => (
            <li key={r.key}>
              <Link
                href={r.href}
                className="group flex h-full flex-col rounded-card border border-line bg-surface p-6 shadow-sm transition-colors hover:border-primary"
              >
                <svg viewBox="0 0 24 24" aria-hidden="true" className="size-8 text-accent" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round">
                  <path d={r.icon} />
                </svg>
                <span className="mt-4 text-lg font-bold text-ink group-hover:text-primary">{t(`routes.${r.key}.title`)}</span>
                <span className="mt-1 text-muted">{t(`routes.${r.key}.body`)}</span>
              </Link>
            </li>
          ))}
        </ul>
      </Container>

      <section className="bg-surface-2/70">
        <Container className="py-14">
          <h2 className="text-2xl font-bold">{t("trustTitle")}</h2>
          <ul className="mt-6 grid gap-6 md:grid-cols-3">
            {(["sources", "independent", "private"] as const).map((k) => (
              <li key={k} className="flex gap-3">
                <span aria-hidden="true" className="mt-1 text-xl text-primary">◆</span>
                <p className="text-ink">{t(`trust.${k}`)}</p>
              </li>
            ))}
          </ul>
        </Container>
      </section>
    </>
  );
}
