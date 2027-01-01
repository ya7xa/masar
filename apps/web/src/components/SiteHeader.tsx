import { useLocale, useTranslations } from "next-intl";
import { Link } from "@/components/LocaleLink";
import { LocaleSwitcher } from "./LocaleSwitcher";
import { LogoMark } from "./Logo";
import { Container } from "./ui";

const NAV = [
  ["start", "/start"],
  ["funding", "/funding"],
  ["guide", "/guide"],
  ["help", "/help"],
  ["tools", "/tools"],
] as const;

function SearchForm({ id }: { id: string }) {
  const t = useTranslations("common");
  const locale = useLocale();
  return (
    <form role="search" action={`/${locale}/search`} method="get" className="relative w-full">
      <label htmlFor={id} className="sr-only">
        {t("searchLabel")}
      </label>
      <input
        id={id}
        name="q"
        type="search"
        required
        minLength={2}
        maxLength={200}
        placeholder={t("searchPlaceholder")}
        className="min-h-11 w-full rounded-full border border-line bg-surface px-4 pe-12 text-base text-ink placeholder:text-muted"
      />
      <button
        type="submit"
        className="absolute end-1 top-1/2 inline-flex size-9 -translate-y-1/2 items-center justify-center rounded-full text-primary hover:bg-primary-soft"
      >
        <span className="sr-only">{t("search")}</span>
        <svg viewBox="0 0 24 24" aria-hidden="true" className="size-5" fill="none" stroke="currentColor" strokeWidth="2">
          <circle cx="11" cy="11" r="7" />
          <path d="m20 20-3.5-3.5" strokeLinecap="round" />
        </svg>
      </button>
    </form>
  );
}

export function SiteHeader() {
  const t = useTranslations("common");
  return (
    <header className="sticky top-0 z-30 border-b border-line bg-bg/95 backdrop-blur">
      <div className="bg-primary text-on-primary">
        <Container className="py-1.5 text-center text-sm font-medium">{t("independent")}</Container>
      </div>
      <Container className="flex items-center gap-4 py-3">
        <Link href="/" className="flex shrink-0 items-center gap-2.5" aria-label={t("siteName")}>
          <LogoMark className="size-9" />
          <span className="text-xl font-bold text-ink">{t("siteName")}</span>
        </Link>
        <nav aria-label={t("menu")} className="hidden lg:block">
          <ul className="flex items-center gap-1">
            {NAV.map(([key, href]) => (
              <li key={key}>
                <Link
                  href={href}
                  className="inline-flex min-h-11 items-center rounded-full px-3.5 font-medium text-ink hover:bg-surface-2"
                >
                  {t(`nav.${key}`)}
                </Link>
              </li>
            ))}
          </ul>
        </nav>
        <div className="ms-auto hidden w-64 md:block">
          <SearchForm id="site-search" />
        </div>
        <div className="ms-auto md:ms-0">
          <LocaleSwitcher />
        </div>
        <details className="relative lg:hidden">
          <summary className="inline-flex min-h-11 cursor-pointer list-none items-center gap-2 rounded-full border border-line px-4 font-semibold">
            <svg viewBox="0 0 24 24" aria-hidden="true" className="size-5" fill="none" stroke="currentColor" strokeWidth="2">
              <path d="M4 7h16M4 12h16M4 17h16" strokeLinecap="round" />
            </svg>
            {t("menu")}
          </summary>
          <div className="absolute end-0 mt-2 w-72 rounded-card border border-line bg-surface p-3 shadow-lg">
            <div className="mb-3 md:hidden">
              <SearchForm id="menu-search" />
            </div>
            <ul>
              {[...NAV, ["about", "/about"] as const].map(([key, href]) => (
                <li key={key}>
                  <Link href={href} className="flex min-h-11 items-center rounded-lg px-3 font-medium hover:bg-surface-2">
                    {t(`nav.${key}`)}
                  </Link>
                </li>
              ))}
            </ul>
          </div>
        </details>
      </Container>
    </header>
  );
}
