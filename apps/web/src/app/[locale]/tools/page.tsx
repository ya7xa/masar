import type { Metadata } from "next";
import { getTranslations, setRequestLocale } from "next-intl/server";
import { BreakEvenCalculator, LoanCalculator, StartupCostCalculator } from "@/components/Calculators";
import { ClientIntl } from "@/components/ClientIntl";
import { Container, PageHeader } from "@/components/ui";

export async function generateMetadata({ params }: { params: Promise<{ locale: string }> }): Promise<Metadata> {
  const { locale } = await params;
  const t = await getTranslations({ locale, namespace: "tools" });
  return { title: t("title"), description: t("lead") };
}

export default async function ToolsPage({ params }: { params: Promise<{ locale: string }> }) {
  const { locale } = await params;
  setRequestLocale(locale);
  const t = await getTranslations("tools");
  const c = await getTranslations("common");
  return (
    <>
      <PageHeader title={t("title")} lead={t("lead")} />
      <Container className="max-w-4xl space-y-6 py-10">
        <ClientIntl namespaces={["tools"]}>
          <LoanCalculator />
          <StartupCostCalculator />
          <BreakEvenCalculator />
        </ClientIntl>
        <p className="text-sm text-muted">{c("notAdvice")}</p>
      </Container>
    </>
  );
}
