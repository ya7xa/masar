import type { Locale } from "@masar/api-client";
import type { Metadata } from "next";
import { getTranslations, setRequestLocale } from "next-intl/server";
import { Badge, Button, Card, Container, ExternalLink, PageHeader } from "@/components/ui";
import { serverApi } from "@/lib/api-server";

export async function generateMetadata({ params }: { params: Promise<{ locale: string }> }): Promise<Metadata> {
  const { locale } = await params;
  const t = await getTranslations({ locale, namespace: "help" });
  return { title: t("title"), description: t("lead") };
}

export default async function HelpPage({
  params,
  searchParams,
}: {
  params: Promise<{ locale: Locale }>;
  searchParams: Promise<{ governorate?: string }>;
}) {
  const { locale } = await params;
  const { governorate } = await searchParams;
  setRequestLocale(locale);
  const t = await getTranslations("help");
  const api = serverApi(locale);
  const [orgs, govs, centres] = await Promise.all([
    api.GET("/api/v1/organisations"),
    api.GET("/api/v1/governorates"),
    api.GET("/api/v1/centres", { params: { query: governorate ? { governorate } : {} } }),
  ]);
  const govName = new Map((govs.data ?? []).map((g) => [g.code, g.name]));

  return (
    <>
      <PageHeader title={t("title")} lead={t("lead")} />
      <Container className="space-y-12 py-10">
        <section aria-labelledby="bodies">
          <h2 id="bodies" className="text-2xl font-bold">
            {t("bodies")}
          </h2>
          <ul className="mt-4 grid gap-4 md:grid-cols-2 lg:grid-cols-3">
            {(orgs.data ?? []).map((o) => (
              <li key={o.slug}>
                <Card className="h-full">
                  <h3 className="text-lg font-bold">{o.name}</h3>
                  <p className="mt-2 text-muted">{o.description}</p>
                  <p className="mt-3 text-sm">
                    {o.website_url ? (
                      <ExternalLink href={o.website_url} className="font-semibold text-primary">
                        {t("website")}
                      </ExternalLink>
                    ) : (
                      <span className="text-muted">{t("websitePending")}</span>
                    )}
                  </p>
                </Card>
              </li>
            ))}
          </ul>
        </section>

        <section aria-labelledby="centres">
          <h2 id="centres" className="text-2xl font-bold">
            {t("centres")}
          </h2>
          <form method="get" className="mt-4 flex flex-wrap items-end gap-3">
            <div>
              <label htmlFor="gov" className="block font-semibold">
                {t("governorate")}
              </label>
              <select id="gov" name="governorate" defaultValue={governorate ?? ""} className="mt-1 min-h-11 rounded-xl border-2 border-line bg-surface px-3">
                <option value="">{t("allGovernorates")}</option>
                {(govs.data ?? []).map((g) => (
                  <option key={g.code} value={g.code}>
                    {g.name}
                  </option>
                ))}
              </select>
            </div>
            <Button type="submit" variant="secondary">
              {t("filter")}
            </Button>
          </form>
          {(centres.data ?? []).length === 0 ? (
            <Card className="mt-6">
              <p>{t("noCentres")}</p>
            </Card>
          ) : (
            <ul className="mt-6 grid gap-4 md:grid-cols-2">
              {(centres.data ?? []).map((c) => (
                <li key={c.slug}>
                  <Card className="h-full">
                    <div className="flex flex-wrap items-center gap-2">
                      <h3 className="text-lg font-bold">{c.name}</h3>
                      {c.is_demo ? <Badge tone="possible">{t("demo")}</Badge> : null}
                    </div>
                    <p className="mt-1 text-muted">{govName.get(c.governorate) ?? c.governorate}</p>
                    {c.address ? <p className="mt-2">{c.address}</p> : null}
                    {c.hours ? <p className="text-sm text-muted">{c.hours}</p> : null}
                    {c.phone ? (
                      <p className="mt-2">
                        {t("phone")}:{" "}
                        <a href={`tel:${c.phone}`} dir="ltr" className="text-primary underline">
                          {c.phone}
                        </a>
                      </p>
                    ) : null}
                  </Card>
                </li>
              ))}
            </ul>
          )}
        </section>
      </Container>
    </>
  );
}
