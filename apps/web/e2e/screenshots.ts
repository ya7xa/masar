/**
 * Visual check: screenshots of key pages in RTL and LTR, light and dark, mobile and desktop.
 *   CHROME_PATH=/usr/bin/google-chrome pnpm exec tsx e2e/screenshots.ts   (or node --experimental-strip-types)
 */
import { chromium } from "@playwright/test";

const base = process.env.E2E_BASE_URL ?? "http://localhost:3000";
const pages = ["", "/start", "/plan", "/funding", "/guide/riyada-entrepreneurship-card", "/help", "/tools"];
const profile = JSON.stringify({ stage: "idea", owner_status: "omani", has_cr: false, has_riyada_card: false, funding_purpose: "start", funding_need_baisa: 15000000 });

const browser = await chromium.launch(process.env.CHROME_PATH ? { executablePath: process.env.CHROME_PATH } : {});
for (const scheme of ["light", "dark"] as const) {
  for (const [name, viewport] of [["mobile", { width: 390, height: 844 }], ["desktop", { width: 1366, height: 900 }]] as const) {
    const ctx = await browser.newContext({ viewport, colorScheme: scheme, deviceScaleFactor: 1 });
    await ctx.addInitScript((p) => window.localStorage.setItem("masar.profile.v1", p), profile);
    const page = await ctx.newPage();
    for (const locale of ["ar", "en"]) {
      for (const p of pages) {
        if (scheme === "dark" && p !== "" && p !== "/plan") continue;
        await page.goto(`${base}/${locale}${p}`, { waitUntil: "networkidle" });
        const slug = (p || "/home").slice(1).replace(/\//g, "_");
        await page.screenshot({ path: `screenshots/${scheme}-${name}-${locale}-${slug}.png`, fullPage: name === "desktop" });
      }
    }
    await ctx.close();
  }
}
await browser.close();
