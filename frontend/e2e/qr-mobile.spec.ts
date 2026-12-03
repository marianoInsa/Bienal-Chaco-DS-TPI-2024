import { test, expect, type Page } from "@playwright/test";

async function loginVisualizador(page: Page) {
  await page.goto("/login");
  await page.getByPlaceholder("Email").fill("visualizador@qr.com");
  await page.getByPlaceholder("Contraseña").fill("visualizador");
  await page.getByRole("button", { name: /iniciar sesión/i }).click();
  await expect(page).toHaveURL(/\/Esculturas|\/$/, { timeout: 15000 });
}

test.describe("QR mobile viewports", () => {
  test("QR renders in-bounds on 3 viewports + Ampliar fullscreen", async ({
    page,
    context,
  }) => {
    await loginVisualizador(page);
    await page.goto("/Esculturas");

    // Open the first card modal
    const firstCard = page.locator(".cursor-pointer").first();
    await expect(firstCard).toBeVisible({ timeout: 15000 });
    await firstCard.click();

    // Wait for #qr svg to appear
    const qrSvg = page.locator("#qr svg");
    await expect(qrSvg).toBeVisible({ timeout: 15000 });

    const viewports = [
      { width: 360, height: 640 },
      { width: 390, height: 844 },
      { width: 412, height: 915 },
    ];

    for (const vp of viewports) {
      await page.setViewportSize(vp);
      // Wait a tick for layout to settle
      await page.waitForTimeout(500);
      const box = await qrSvg.boundingBox();
      expect(box, `QR boundingBox null at ${vp.width}x${vp.height}`).toBeTruthy();
      if (box) {
        expect(box.x, `x>=0 at ${vp.width}`).toBeGreaterThanOrEqual(0);
        expect(box.y, `y>=0 at ${vp.height}`).toBeGreaterThanOrEqual(0);
        expect(
          box.x + box.width,
          `x+w<=viewport.width at ${vp.width}`,
        ).toBeLessThanOrEqual(vp.width + 1);
        expect(
          box.y + box.height,
          `y+h<=viewport.height at ${vp.height}`,
        ).toBeLessThanOrEqual(vp.height + 1);
      }
    }

    // Test Ampliar on 390x844
    await page.setViewportSize({ width: 390, height: 844 });
    await page.waitForTimeout(300);

    const ampliar = page.getByRole("button", { name: /ampliar/i });
    await expect(ampliar).toBeVisible({ timeout: 5000 });
    await ampliar.click();

    // Fullscreen overlay dialog should appear
    const dialog = page.getByRole("dialog");
    await expect(dialog).toBeVisible({ timeout: 5000 });

    // Measure the SVG inside the fullscreen dialog
    const fullQr = dialog.locator("svg").first();
    await expect(fullQr).toBeVisible({ timeout: 5000 });
    const fullBox = await fullQr.boundingBox();
    expect(fullBox).toBeTruthy();
    if (fullBox) {
      expect(fullBox.x).toBeGreaterThanOrEqual(0);
      expect(fullBox.y).toBeGreaterThanOrEqual(0);
      expect(fullBox.x + fullBox.width).toBeLessThanOrEqual(390 + 1);
      expect(fullBox.y + fullBox.height).toBeLessThanOrEqual(844 + 1);
    }

    // Press Escape to close fullscreen
    await page.keyboard.press("Escape");
    await expect(dialog).not.toBeVisible({ timeout: 5000 });
  });
});
