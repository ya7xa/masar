"use client";
import NextLink from "next/link";
import { useParams } from "next/navigation";
import type { ComponentProps } from "react";

/**
 * Locale-aware link built only on next/link, so pages that need no translations in the
 * browser do not download the i18n client library. `href` is written without the locale.
 */
export function Link({ href, ...props }: Omit<ComponentProps<typeof NextLink>, "href"> & { href: string }) {
  const { locale } = useParams<{ locale?: string }>();
  const prefix = locale === "en" ? "/en" : "/ar";
  const target = href === "/" ? prefix : `${prefix}${href}`;
  return <NextLink href={target} {...props} />;
}
