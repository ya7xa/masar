import type { Metadata } from "next";
import { getTranslations, setRequestLocale } from "next-intl/server";
import { Card, Container, PageHeader } from "@/components/ui";

export async function generateMetadata({ params }: { params: Promise<{ locale: string }> }): Promise<Metadata> {
  const { locale } = await params;
  const t = await getTranslations({ locale, namespace: "about" });
  return { title: t("title") };
}

export default async function AboutPage({ params }: { params: Promise<{ locale: string }> }) {
  const { locale } = await params;
  setRequestLocale(locale);
  const t = await getTranslations("about");
  const c = await getTranslations("common");
  const sections = [
    ["independenceTitle", c("independentLong")],
    ["sourcesTitle", t("sources")],
    ["privacyTitle", t("privacy")],
    ["adviceTitle", t("advice")],
    ["feedbackTitle", t("feedback")],
  ] as const;
  return (
    <>
      <PageHeader title={t("title")} lead={c("tagline")} />
      <Container className="max-w-3xl space-y-5 py-10">
        {sections.map(([title, body]) => (
          <Card key={title}>
            <h2 className="text-xl font-bold">{t(title)}</h2>
            <p className="mt-2">{body}</p>
          </Card>
        ))}
      </Container>
    </>
  );
}
