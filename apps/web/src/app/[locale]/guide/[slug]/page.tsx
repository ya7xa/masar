import type { Locale } from "@masar/api-client";
import type { Metadata } from "next";
import { notFound } from "next/navigation";
import { getTranslations, setRequestLocale } from "next-intl/server";
import { Markdown } from "@/components/Markdown";
import { SourceList, VerificationNotes } from "@/components/SourceList";
import { Badge, ButtonLink, Card, Container } from "@/components/ui";
import { Link } from "@/components/LocaleLink";
import { serverApi } from "@/lib/api-server";

type Params = { params: Promise<{ locale: Locale; slug: string }> };

async function load(locale: Locale, slug: string) {
  const { data } = await serverApi(locale).GET("/api/v1/articles/{slug}", { params: { path: { slug } } });
  return data ?? null;
}

export async function generateMetadata({ params }: Params): Promise<Metadata> {
  const { locale, slug } = await params;
  const a = await load(locale, slug);
  return a ? { title: a.title, description: a.summary } : {};
}

export default async function ArticlePage({ params }: Params) {
  const { locale, slug } = await params;
  setRequestLocale(locale);
  const [a, programmes] = await Promise.all([
    load(locale, slug),
    serverApi(locale).GET("/api/v1/programmes"),
  ]);
  if (!a) notFound();
  const names = new Map((programmes.data?.items ?? []).map((x) => [x.slug, x.name]));
  const t = await getTranslations("guide");
  const p = await getTranslations("plan");
  return (
    <Container className="py-10">
      <article className="mx-auto max-w-3xl">
        <Link href="/guide" className="text-sm font-semibold text-primary hover:underline">
          <span aria-hidden="true" className="me-1 inline-block rtl:-scale-x-100">←</span>
          {t("title")}
        </Link>
        <div className="mt-4">
          <Badge tone="accent">{t(`categories.${a.category as "plan"}`)}</Badge>
        </div>
        <h1 className="mt-3 text-3xl font-bold sm:text-4xl">{a.title}</h1>
        <p className="mt-3 text-lg text-muted">{a.summary}</p>
        <div className="mt-6 text-lg">
          <Markdown>{a.body_md}</Markdown>
        </div>
        <Card className="mt-10">
          <SourceList sources={a.sources} locale={locale} />
          <VerificationNotes notes={[]} lastVerified={a.last_verified_at} locale={locale} />
        </Card>
        {a.related_programme_slugs.length ? (
          <div className="mt-6">
            <h2 className="font-semibold">{t("relatedFunding")}</h2>
            <ul className="mt-2 flex flex-wrap gap-2">
              {a.related_programme_slugs.filter((s) => names.has(s)).map((s) => (
                <li key={s}>
                  <Link href={`/funding/${s}`} className="inline-flex min-h-11 items-center rounded-full border border-line px-4 text-sm hover:bg-surface-2">
                    {names.get(s)}
                  </Link>
                </li>
              ))}
            </ul>
          </div>
        ) : null}
        <ButtonLink href="/start" className="mt-10">
          {p("emptyCta")}
        </ButtonLink>
      </article>
    </Container>
  );
}
