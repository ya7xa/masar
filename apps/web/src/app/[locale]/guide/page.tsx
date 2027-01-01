import type { ArticleListItem, Locale } from "@masar/api-client";
import type { Metadata } from "next";
import { getTranslations, setRequestLocale } from "next-intl/server";
import { Card, Container, PageHeader } from "@/components/ui";
import { Link } from "@/components/LocaleLink";
import { serverApi } from "@/lib/api-server";

const CATEGORIES = ["plan", "launch", "manage", "grow"] as const;

export async function generateMetadata({ params }: { params: Promise<{ locale: string }> }): Promise<Metadata> {
  const { locale } = await params;
  const t = await getTranslations({ locale, namespace: "guide" });
  return { title: t("title"), description: t("lead") };
}

export default async function GuidePage({ params }: { params: Promise<{ locale: Locale }> }) {
  const { locale } = await params;
  setRequestLocale(locale);
  const t = await getTranslations("guide");
  const { data } = await serverApi(locale).GET("/api/v1/articles");
  const items: ArticleListItem[] = data?.items ?? [];
  return (
    <>
      <PageHeader title={t("title")} lead={t("lead")} />
      <Container className="space-y-12 py-10">
        {CATEGORIES.map((cat) => {
          const list = items.filter((a) => a.category === cat);
          if (!list.length) return null;
          return (
            <section key={cat} aria-labelledby={`cat-${cat}`}>
              <h2 id={`cat-${cat}`} className="text-2xl font-bold">
                {t(`categories.${cat}`)}
              </h2>
              <ul className="mt-4 grid gap-4 md:grid-cols-2">
                {list.map((a) => (
                  <li key={a.slug}>
                    <Card className="h-full">
                      <h3 className="text-lg font-bold">
                        <Link href={`/guide/${a.slug}`} className="hover:text-primary hover:underline">
                          {a.title}
                        </Link>
                      </h3>
                      <p className="mt-2 text-muted">{a.summary}</p>
                    </Card>
                  </li>
                ))}
              </ul>
            </section>
          );
        })}
      </Container>
    </>
  );
}
