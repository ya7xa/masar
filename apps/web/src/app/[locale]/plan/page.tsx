import type { Metadata } from "next";
import { getTranslations, setRequestLocale } from "next-intl/server";
import { PlanView } from "@/components/PlanView";
import { ClientIntl } from "@/components/ClientIntl";
import { Container, PageHeader } from "@/components/ui";

export async function generateMetadata({ params }: { params: Promise<{ locale: string }> }): Promise<Metadata> {
  const { locale } = await params;
  const t = await getTranslations({ locale, namespace: "plan" });
  return { title: t("title"), robots: { index: false } };
}

export default async function PlanPage({ params }: { params: Promise<{ locale: string }> }) {
  const { locale } = await params;
  setRequestLocale(locale);
  const t = await getTranslations("plan");
  return (
    <>
      <PageHeader title={t("title")} />
      <Container className="py-10">
        <ClientIntl namespaces={["plan", "common", "funding"]}>
          <PlanView />
        </ClientIntl>
      </Container>
    </>
  );
}
