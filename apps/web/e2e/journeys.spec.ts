import AxeBuilder from "@axe-core/playwright";
import { expect, test } from "@playwright/test";

for (const locale of ["ar", "en"] as const) {
  const dir = locale === "ar" ? "rtl" : "ltr";

  test.describe(`${locale}`, () => {
    test("home page is bilingual, independent and accessible", async ({ page }) => {
      await page.goto(`/${locale}`);
      await expect(page.locator("html")).toHaveAttribute("dir", dir);
      await expect(page.locator("html")).toHaveAttribute("lang", locale);
      const banner = locale === "ar" ? "منصة مستقلة، وليست موقعاً حكومياً." : "Independent platform, not a government website.";
      await expect(page.getByText(banner).first()).toBeVisible();
      const results = await new AxeBuilder({ page }).withTags(["wcag2a", "wcag2aa", "wcag21aa", "wcag22aa"]).analyze();
      const serious = results.violations.filter((v) => v.impact === "serious" || v.impact === "critical");
      expect(serious, JSON.stringify(serious.map((v) => [v.id, v.nodes.length]))).toEqual([]);
    });

    test("guided start builds a plan that survives a reload", async ({ page }) => {
      await page.goto(`/${locale}/start`);
      await page.evaluate(() => window.localStorage.clear());
      await page.reload();
      const next = locale === "ar" ? "التالي" : "Next";
      const choose = async (label: string) => {
        await page.getByLabel(label, { exact: true }).check();
        await page.getByRole("button", { name: next }).click();
      };
      await choose(locale === "ar" ? "مجرد فكرة" : "Just an idea");
      await choose(locale === "ar" ? "مواطن عماني" : "Omani citizen");
      await page.getByRole("combobox").selectOption("muscat");
      await page.getByRole("button", { name: next }).click();
      await page.getByRole("button", { name: locale === "ar" ? "تخطَّ هذا السؤال" : "Skip this question" }).click();
      await choose(locale === "ar" ? "لا" : "No"); // CR
      await choose(locale === "ar" ? "لا" : "No"); // Riyada card
      await choose(locale === "ar" ? "نعم" : "Yes"); // full time
      await page.getByLabel(locale === "ar" ? "لبدء المشروع" : "To start the business").check();
      await page.getByLabel(locale === "ar" ? "كم تقريباً؟ (بالريال العماني، اختياري)" : "About how much? (Omani rials, optional)").fill("15000");
      await page.getByRole("button", { name: locale === "ar" ? "اعرض خطتي" : "See my plan" }).click();

      await expect(page).toHaveURL(new RegExp(`/${locale}/plan`));
      const steps = page.locator("ol > li");
      await expect(steps.first()).toBeVisible();
      expect(await steps.count()).toBeGreaterThanOrEqual(6);
      await expect(page.getByRole("link", { name: locale === "ar" ? /انتقل إلى الخدمة الرسمية/ : /Go to the official service/ }).first()).toHaveAttribute("rel", /noopener/);

      const firstBox = page.getByRole("checkbox").first();
      await firstBox.check();
      await page.reload();
      await expect(page.getByRole("checkbox").first()).toBeChecked();
    });

    test("funding finder explains outcomes and filters Islamic finance", async ({ page }) => {
      await page.goto(`/${locale}/funding`);
      await expect(page.getByText(locale === "ar" ? "ممكن" : "Possible").first()).toBeVisible();
      await page.getByLabel(locale === "ar" ? "التمويل الإسلامي فقط" : "Islamic finance only").check();
      await expect(page.getByTestId("match")).toHaveCount(1);
    });

    test("language switch keeps the page", async ({ page }) => {
      await page.goto(`/${locale}/tools`);
      const other = locale === "ar" ? "en" : "ar";
      await page.getByRole("link", { name: locale === "ar" ? "التبديل إلى الإنجليزية" : "Switch to Arabic" }).click();
      await expect(page).toHaveURL(new RegExp(`/${other}/tools`));
    });
  });
}

test("skip link moves focus to main content", async ({ page }) => {
  await page.goto("/ar");
  await page.keyboard.press("Tab");
  await expect(page.getByRole("link", { name: "انتقل إلى المحتوى الرئيسي" })).toBeFocused();
});

test("unknown pages return 404", async ({ request }) => {
  expect((await request.get("/en/does-not-exist")).status()).toBe(404);
});
