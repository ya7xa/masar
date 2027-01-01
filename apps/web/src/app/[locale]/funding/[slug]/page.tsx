import type { Locale } from "@masar/api-client";
import type { Metadata } from "next";
import { notFound } from "next/navigation";
import { getTranslations, setRequestLocale } from "next-intl/server";
import { SourceList, VerificationNotes } from "@/components/SourceList";
import { Badge, ButtonLink, Card, Container, ExternalLink, PageHeader } from "@/components/ui";
import { serverApi } from "@/lib/api-server";
import { formatBaisa } from "@/lib/format";

type Params = { params: Promise<{ locale: Locale; slug: string }> };

async function load(locale: Locale, slug: string) {
  const { data } = await serverApi(locale).GET("/api/v1/programmes/{slug}", { params: { path: { slug } } });
  return data ?? null;
}

export async function generateMetadata({ params }: Params): Promise<Metadata> {
  const { locale, slug } = await params;
  const p = await load(locale, slug);
  return p ? { title: p.name, description: p.summary } : {};
}

export default async function ProgrammePage({ params }: Params) {
  const { locale, slug } = await params;
  setRequestLocale(locale);
  const p = await load(locale, slug);
  if (!p) notFound();
  const t = await getTranslations("funding");
  const k = await getTranslations("kinds");
  const c = await getTranslations("common");

  const amount =
    p.max_amount_baisa != null && p.min_amount_baisa != null
      ? t("range", { min: formatBaisa(p.min_amount_baisa, locale, true), max: formatBaisa(p.max_amount_baisa, locale, true) })
      : p.max_amount_baisa != null
        ? t("upTo", { amount: formatBaisa(p.max_amount_baisa, locale, true) })
        : "—";
  const islamic = p.islamic_option === true ? t("islamicYes") : p.islamic_option === false ? t("islamicNo") : t("islamicUnknown");

  return (
    <>
      <PageHeader title={p.name} lead={p.summary}>
        <div className="mt-4 flex flex-wrap gap-2">
          <Badge tone="accent">{k(p.kind as "loan")}</Badge>
          <Badge>{p.organisation.name}</Badge>
        </div>
      </PageHeader>
      <Container className="grid gap-8 py-10 lg:grid-cols-[2fr_1fr]">
        <div className="space-y-6">
          <Card>
            <h2 className="text-xl font-bold">{t("about")}</h2>
            <p className="mt-2">{p.details}</p>
          </Card>
          <Card>
            <h2 className="text-xl font-bold">{t("howToApply")}</h2>
            <p className="mt-2">{p.how_to_apply}</p>
            {p.official_url ? (
              <p className="mt-4">
                <ExternalLink href={p.official_url} className="font-semibold text-primary">
                  {c("officialService")}
                </ExternalLink>
              </p>
            ) : null}
          </Card>
          <Card>
            <SourceList sources={p.sources} locale={locale} />
            <VerificationNotes notes={p.needs_verification} lastVerified={p.last_verified_at} locale={locale} />
          </Card>
        </div>
        <aside>
          <Card>
            <dl className="space-y-3">
              <div>
                <dt className="text-sm text-muted">{t("amountLabel")}</dt>
                <dd className="text-lg font-semibold tabular">{amount}</dd>
              </div>
              <div>
                <dt className="text-sm text-muted">{t("islamic")}</dt>
                <dd className="font-semibold">{islamic}</dd>
              </div>
              <div>
                <dt className="text-sm text-muted">{c("responsibleBody")}</dt>
                <dd className="font-semibold">{p.organisation.name}</dd>
              </div>
            </dl>
            <p className="mt-4 text-sm text-muted">{c("decidedBy", { name: p.organisation.name })}</p>
            <ButtonLink href="/funding" variant="secondary" className="mt-4 w-full">
              {t("title")}
            </ButtonLink>
          </Card>
        </aside>
      </Container>
    </>
  );
}
