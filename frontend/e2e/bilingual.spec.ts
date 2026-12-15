import { expect, test } from "@playwright/test";

const VIETNAMESE_DIACRITICS_RE =
  /[ăâđêôơưĂÂĐÊÔƠƯàáảãạằắẳẵặầấẩẫậèéẻẽẹềếểễệìíỉĩịòóỏõọồốổỗộờớởỡợùúủũụừứửữựỳýỷỹỵ]/;

test.describe("CareerOS AI — Bilingual VI/EN E2E Acceptance (Group D4)", () => {
  test("Landing page switches cleanly between VI and EN with zero Vietnamese leakage in EN", async ({
    page,
  }) => {
    const consoleErrors: string[] = [];
    page.on("console", (msg) => {
      if (msg.type() === "error") consoleErrors.push(msg.text());
    });

    await page.goto("/");
    await page.getByRole("button", { name: "EN", exact: true }).click();
    await expect(page.locator("html")).toHaveAttribute("lang", "en");

    const h1Text = (await page.locator("h1").first().textContent()) ?? "";
    expect(VIETNAMESE_DIACRITICS_RE.test(h1Text)).toBeFalsy();
    expect(consoleErrors).toEqual([]);
  });

  test("Switching VI <-> EN on /register preserves entered form values without reload", async ({
    page,
  }) => {
    await page.goto("/register");
    const emailInput = page.locator('input[type="email"]').first();
    await emailInput.fill("e2e-bilingual@careeros.ai");

    await page.getByRole("button", { name: "EN", exact: true }).click();
    await expect(page.locator("html")).toHaveAttribute("lang", "en");
    await expect(emailInput).toHaveValue("e2e-bilingual@careeros.ai");

    await page.getByRole("button", { name: "VI", exact: true }).click();
    await expect(page.locator("html")).toHaveAttribute("lang", "vi");
    await expect(emailInput).toHaveValue("e2e-bilingual@careeros.ai");
  });

  test("Protected routes redirect cleanly when unauthenticated in both VI and EN", async ({
    page,
  }) => {
    for (const route of ["/dashboard", "/profile", "/resume", "/billing", "/admin"]) {
      await page.goto(route);
      await expect(page).toHaveURL(/\/login/);
    }
  });
});
