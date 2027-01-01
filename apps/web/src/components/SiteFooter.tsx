import { useTranslations } from "next-intl";
import { Link } from "@/components/LocaleLink";
import { LogoMark } from "./Logo";
import { Container } from "./ui";

export function SiteFooter() {
  const t = useTranslations("common");
  const year = new Date().getFullYear();
  return (
    <footer className="mt-20 border-t border-line bg-surface-2">
      <Container className="grid gap-8 py-10 md:grid-cols-[2fr_1fr]">
        <div>
          <div className="flex items-center gap-2.5">
            <LogoMark className="size-8" />
            <span className="text-lg font-bold">{t("siteName")}</span>
          </div>
          <p className="mt-3 max-w-xl font-semibold text-ink">{t("independentLong")}</p>
          <p className="mt-2 max-w-xl text-sm text-muted">{t("footerSources")}</p>
          <p className="mt-2 text-sm text-muted">{t("notAdvice")}</p>
        </div>
        <nav aria-label={t("siteName")}>
          <ul className="space-y-1">
            {(["start", "funding", "guide", "help", "tools", "about"] as const).map((k) => (
              <li key={k}>
                <Link href={k === "start" ? "/start" : `/${k}`} className="inline-flex min-h-11 items-center hover:underline">
                  {t(`nav.${k}`)}
                </Link>
              </li>
            ))}
          </ul>
        </nav>
      </Container>
      <Container className="border-t border-line py-4 text-sm text-muted">{t("footerRights", { year })}</Container>
    </footer>
  );
}
