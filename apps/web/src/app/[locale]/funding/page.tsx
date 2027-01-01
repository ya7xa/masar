import type { Metadata } from "next";
import { getTranslations, setRequestLocale } from "next-intl/server";
import { FundingFinder } from "@/components/FundingFinder";
import { ClientIntl } from "@/components/ClientIntl";
import { Container, PageHeader } from "@/components/ui";

export async function generateMetadata({ params }: { params: Promise<{ locale: string }> }): Promise<Metadata> {
  const { locale } = await params;
  const t = await getTranslations({ locale, namespace: "funding" });
  return { title: t("title"), description: t("lead") };
}

export default async function FundingPage({ params }: { params: Promise<{ locale: string }> }) {
  const { locale } = await params;
  setRequestLocale(locale);
  const t = await getTranslations("funding");
  return (
    <>
      <PageHeader title={t("title")} lead={t("lead")} />
      <Container className="py-10">
        <ClientIntl namespaces={["funding", "kinds", "start", "common"]}>
          <FundingFinder />
        </ClientIntl>
      </Container>
    </>
  );
}
