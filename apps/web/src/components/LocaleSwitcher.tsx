import { headers } from "next/headers";
import Link from "next/link";
import { getLocale, getTranslations } from "next-intl/server";

/** Server-rendered: no client JavaScript needed to switch language. */
export async function LocaleSwitcher() {
  const locale = await getLocale();
  const t = await getTranslations("common");
  const other = locale === "ar" ? "en" : "ar";
  const path = (await headers()).get("x-masar-pathname") ?? `/${locale}`;
  const target = path.replace(/^\/(ar|en)(?=\/|$)/, `/${other}`) || `/${other}`;
  return (
    <Link
      href={target.startsWith(`/${other}`) ? target : `/${other}`}
      hrefLang={other}
      lang={other}
      prefetch={false}
      aria-label={t("switchLanguageLabel")}
      className="inline-flex min-h-11 items-center rounded-full border border-line px-4 text-sm font-semibold text-ink hover:bg-surface-2"
    >
      {t("switchLanguage")}
    </Link>
  );
}
