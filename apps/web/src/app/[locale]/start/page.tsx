import type { Locale } from "@masar/api-client";
import type { Metadata } from "next";
import { getTranslations, setRequestLocale } from "next-intl/server";
import { Wizard } from "@/components/Wizard";
import { ClientIntl } from "@/components/ClientIntl";
import { Container } from "@/components/ui";
import { serverApi } from "@/lib/api-server";

export async function generateMetadata({ params }: { params: Promise<{ locale: string }> }): Promise<Metadata> {
  const { locale } = await params;
  const t = await getTranslations({ locale, namespace: "start" });
  return { title: t("title") };
}

export default async function StartPage({ params }: { params: Promise<{ locale: Locale }> }) {
  const { locale } = await params;
  setRequestLocale(locale);
  const t = await getTranslations("start");
  const api = serverApi(locale);
  const [govs, sectors] = await Promise.all([api.GET("/api/v1/governorates"), api.GET("/api/v1/sectors")]);
  return (
    <Container className="py-10 sm:py-14">
      <h1 className="sr-only">{t("title")}</h1>
      <ClientIntl namespaces={["start", "common"]}>
        <Wizard governorates={govs.data ?? []} sectors={sectors.data ?? []} />
      </ClientIntl>
    </Container>
  );
}
