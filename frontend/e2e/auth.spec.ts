import { test, expect } from "@playwright/test";

test.describe("Authentication", () => {
  test("admin login navigates to /admin", async ({ page }) => {
    await page.goto("/login");
    await page.getByPlaceholder("Email").fill("admin@admin.com");
    await page.getByPlaceholder("Contraseña").fill("admin");
    await page.getByRole("button", { name: /iniciar sesión/i }).click();
    await expect(page).toHaveURL(/\/admin/, { timeout: 15000 });
  });

  test("/admin/escultores shows a table with rows (admin)", async ({ page }) => {
    // Login as admin
    await page.goto("/login");
    await page.getByPlaceholder("Email").fill("admin@admin.com");
    await page.getByPlaceholder("Contraseña").fill("admin");
    await page.getByRole("button", { name: /iniciar sesión/i }).click();
    await expect(page).toHaveURL(/\/admin/, { timeout: 15000 });

    await page.goto("/admin/escultores");
    // Wait for the table to render
    const table = page.locator("table");
    await expect(table).toBeVisible({ timeout: 15000 });
    const rows = table.locator("tbody tr");
    await expect(rows.first()).toBeVisible({ timeout: 15000 });
  });

  test("guest /Esculturas shows search and cards", async ({ page }) => {
    await page.goto("/Esculturas");
    const searchBtn = page.getByRole("button", { name: /buscar/i });
    await expect(searchBtn).toBeVisible({ timeout: 15000 });
    // At least one card with an image
    const imgs = page.locator("img").first();
    await expect(imgs).toBeVisible({ timeout: 15000 });
  });
});
