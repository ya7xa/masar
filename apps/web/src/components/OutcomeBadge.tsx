import { useTranslations } from "next-intl";
import { Badge } from "./ui";

const icons = { likely: "✓", possible: "≈", unlikely: "✕" } as const;

export function OutcomeBadge({ outcome }: { outcome: "likely" | "possible" | "unlikely" }) {
  const t = useTranslations("funding");
  return (
    <Badge tone={outcome} className="font-semibold">
      <span aria-hidden="true">{icons[outcome]}</span>
      {t(`outcome.${outcome}`)}
    </Badge>
  );
}
