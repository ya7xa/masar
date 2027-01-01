import type { Locale } from "@masar/api-client";
import type { Metadata } from "next";
import { getTranslations, setRequestLocale } from "next-intl/server";
import { Badge, ButtonLink, Card, Container, PageHeader } from "@/components/ui";
import { Link } from "@/components/LocaleLink";
import { serverApi } from "@/lib/api-server";

export async function generateMetadata({ params }: { params: Promise<{ locale: string }> }): Promise<Metadata> {
  const { locale } = await params;
  const t = await getTranslations({ locale, namespace: "search" });
  return { title: t("title"), robots: { index: false } };
}

const HREF = { programme: "/funding/", article: "/guide/", step: "/start" } as const;

export default async function SearchPage({
  params,
  searchParams,
}: {
  params: Promise<{ locale: Locale }>;
  searchParams: Promise<{ q?: string }>;
}) {
  const { locale } = await params;
  const q = ((await searchParams).q ?? "").slice(0, 200).trim();
  setRequestLocale(locale);
  const t = await getTranslations("search");
  const p = await getTranslations("plan");
  const hits = q.length >= 2 ? ((await serverApi(locale).GET("/api/v1/search", { params: { query: { q } } })).data ?? []) : [];

  return (
    <>
      <PageHeader title={t("title")}>
        <form method="get" className="mt-6 flex max-w-xl gap-2" role="search">
          <label htmlFor="q" className="sr-only">
            {t("title")}
          </label>
          <input id="q" name="q" type="search" defaultValue={q} required minLength={2} maxLength={200} className="min-h-12 flex-1 rounded-full border-2 border-line bg-surface px-5 text-lg" />
          <button type="submit" className="min-h-12 rounded-full bg-primary px-6 font-semibold text-on-primary">
            {t("title")}
          </button>
        </form>
      </PageHeader>
      <Container className="py-10">
        {q ? (
          <p className="font-semibold text-muted" aria-live="polite">
            {t("results", { count: hits.length, q })}
          </p>
        ) : null}
        {q && hits.length === 0 ? (
          <Card className="mt-6">
            <p>{t("none")}</p>
            <ButtonLink href="/start" className="mt-4">
              {p("emptyCta")}
            </ButtonLink>
          </Card>
        ) : (
          <ul className="mt-6 space-y-3">
            {hits.map((h) => {
              const type = h.entity_type as keyof typeof HREF;
              const href = type === "step" ? HREF.step : `${HREF[type]}${h.slug}`;
              return (
                <li key={`${h.entity_type}-${h.slug}`}>
                  <Card>
                    <Badge tone="accent">{t(`types.${type}`)}</Badge>
                    <h2 className="mt-2 text-lg font-bold">
                      <Link href={href} className="hover:text-primary hover:underline">
                        {h.title}
                      </Link>
                    </h2>
                    <p className="mt-1 text-muted">{h.summary}</p>
                  </Card>
                </li>
              );
            })}
          </ul>
        )}
      </Container>
    </>
  );
}
