import { test, expect } from "@playwright/test";

const API_BASE = process.env.BACKEND_URL || "http://127.0.0.1:8000";

async function adminToken(): Promise<string> {
  const res = await fetch(`${API_BASE}/login`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ correo: "admin@admin.com", contrasenia_hasheada: "admin" }),
  });
  if (!res.ok) throw new Error(`admin login failed: ${res.status}`);
  const data = await res.json();
  return data.token.access_token;
}

async function viewerToken(): Promise<string> {
  const res = await fetch(`${API_BASE}/login`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      correo: "visualizador@qr.com",
      contrasenia_hasheada: "visualizador",
    }),
  });
  if (!res.ok) throw new Error(`viewer login failed: ${res.status}`);
  const data = await res.json();
  return data.token.access_token;
}

async function registerVoter(
  email: string,
  password: string,
): Promise<{ userId: number; accessToken: string }> {
  const res = await fetch(`${API_BASE}/register`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      nombre: "E2E",
      apellido: "Test",
      correo: email,
      contrasenia_hasheada: password,
      rol: "votante",
    }),
  });
  if (!res.ok) {
    const txt = await res.text();
    throw new Error(`register failed: ${res.status} ${txt}`);
  }
  const data = await res.json();
  return {
    userId: data.user.id,
    accessToken: data.token.access_token,
  };
}

async function getFirstObraId(): Promise<number> {
  const res = await fetch(`${API_BASE}/obras?page=1`);
  if (!res.ok) throw new Error(`GET /obras failed: ${res.status}`);
  const data = await res.json();
  const items = data.items ?? data;
  if (!Array.isArray(items) || items.length === 0) {
    throw new Error("No obras available for testing");
  }
  return items[0].id as number;
}

async function getQrToken(obraId: number, viewerAccessToken: string): Promise<string> {
  const res = await fetch(`${API_BASE}/qr?obra_id=${obraId}`, {
    headers: { Authorization: `Bearer ${viewerAccessToken}` },
  });
  if (!res.ok) throw new Error(`GET /qr failed: ${res.status}`);
  const data = await res.json();
  return data.qr_token as string;
}

test.describe("Vote E2E", () => {
  test.setTimeout(120_000);

  test("register voter, vote 5 stars, see thank-you, cleanup", async ({ page }) => {
    const timestamp = Date.now();
    const voterEmail = `e2e+${timestamp}@example.com`;
    const voterPassword = "test1234";

    // Cleanup state — kept even when a step fails.
    let adminBearer = "";
    let viewerTok = "";
    let voterUserId = 0;
    let obraId = 0;

    try {
      // 1. Register the voter FIRST so we can always clean up if anything else fails.
      const voter = await registerVoter(voterEmail, voterPassword);
      voterUserId = voter.userId;

      // 2. Fetch admin token sequentially BEFORE parallel calls, so cleanup can
      //    delete the user even if viewerToken/getFirstObraId rejects.
      adminBearer = await adminToken();

      // 3. Now fetch viewer token + obra in parallel (no side-effects on DB users).
      const [vTok, obra] = await Promise.all([
        viewerToken(),
        getFirstObraId(),
      ]);
      viewerTok = vTok;
      obraId = obra;

      // 3. Initial QR token for the pre-login visit.
      const qrToken = await getQrToken(obraId, viewerTok);

      // 4. Navigate to the QR page (no session yet).
      await page.goto(`/Esculturas/${obraId}/${encodeURIComponent(qrToken)}`);
      const fiveStars = page.getByRole("button", { name: "5 estrellas" });
      await expect(fiveStars).toBeVisible({ timeout: 20000 });

      // 5. Select 5 stars and click Votar.
      await fiveStars.click();
      await page.getByRole("button", { name: /^votar$/i }).click();

      // 6. Must redirect to /login?next=...
      await expect(page).toHaveURL(/\/login\?next=/, { timeout: 15000 });

      // 7. Login with the new voter.
      await page.getByPlaceholder("Email").fill(voterEmail);
      await page.getByPlaceholder("Contraseña").fill(voterPassword);
      await page.getByRole("button", { name: /iniciar sesión/i }).click();

      // 8. After login, must redirect back to the obra page.
      await expect(page).toHaveURL(new RegExp(`/Esculturas/${obraId}/`), {
        timeout: 20000,
      });

      // 9. Refresh the QR token (original expires in ~60s) and navigate to the fresh URL
      //    before selecting stars and submitting the vote.
      const freshToken = await getQrToken(obraId, viewerTok);
      await page.goto(`/Esculturas/${obraId}/${encodeURIComponent(freshToken)}`);

      const fiveStars2 = page.getByRole("button", { name: "5 estrellas" });
      await expect(fiveStars2).toBeVisible({ timeout: 15000 });
      await fiveStars2.click();
      await page.getByRole("button", { name: /^votar$/i }).click();

      // 10. Verify thank-you message.
      await expect(page.getByText(/gracias por tu voto/i)).toBeVisible({
        timeout: 15000,
      });
    } finally {
      // Cleanup with admin token.
      // Delete vote only if obraId is set (vote was attempted).
      if (adminBearer && voterUserId && obraId) {
        await fetch(`${API_BASE}/votos/${voterUserId}/${obraId}`, {
          method: "DELETE",
          headers: { Authorization: `Bearer ${adminBearer}` },
        }).catch(() => {});
      }
      // Delete user whenever adminBearer && voterUserId (even if obra lookup failed).
      if (adminBearer && voterUserId) {
        await fetch(`${API_BASE}/usuarios/${voterUserId}`, {
          method: "DELETE",
          headers: { Authorization: `Bearer ${adminBearer}` },
        }).catch(() => {});
      }
    }
  });
});
