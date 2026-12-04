import { afterEach, describe, expect, it } from "vitest";
import { verifyAccessToken } from "../jwt";

function toBase64Url(input: string | Uint8Array): string {
  const bytes = typeof input === "string" ? new TextEncoder().encode(input) : input;
  return Buffer.from(bytes)
    .toString("base64")
    .replace(/\+/g, "-")
    .replace(/\//g, "_")
    .replace(/=+$/, "");
}

async function signJwt(payload: Record<string, unknown>, secret: string): Promise<string> {
  const header = toBase64Url(JSON.stringify({ alg: "HS256", typ: "JWT" }));
  const body = toBase64Url(JSON.stringify(payload));
  const data = `${header}.${body}`;
  const key = await crypto.subtle.importKey(
    "raw",
    new TextEncoder().encode(secret),
    { name: "HMAC", hash: "SHA-256" },
    false,
    ["sign"],
  );
  const sig = await crypto.subtle.sign("HMAC", key, new TextEncoder().encode(data));
  return `${data}.${toBase64Url(new Uint8Array(sig))}`;
}

describe("verifyAccessToken", () => {
  const originalSecret = process.env.SECRET_KEY;

  afterEach(() => {
    process.env.SECRET_KEY = originalSecret;
  });

  it("accepts a valid HS256 token and returns SessionUser", async () => {
    process.env.SECRET_KEY = "unit-test-secret";
    const token = await signJwt(
      { id: 42, rol: "admin", sub: "admin@admin.com", exp: Math.floor(Date.now() / 1000) + 300 },
      "unit-test-secret",
    );
    const user = await verifyAccessToken(token);
    expect(user).toEqual({ id: 42, rol: "admin", correo: "admin@admin.com" });
  });

  it("rejects an expired token", async () => {
    process.env.SECRET_KEY = "unit-test-secret";
    const token = await signJwt(
      { id: 1, rol: "votante", sub: "v@x.com", exp: Math.floor(Date.now() / 1000) - 10 },
      "unit-test-secret",
    );
    expect(await verifyAccessToken(token)).toBeNull();
  });

  it("rejects a token signed with a different secret", async () => {
    process.env.SECRET_KEY = "unit-test-secret";
    const token = await signJwt(
      { id: 1, rol: "votante", sub: "v@x.com", exp: Math.floor(Date.now() / 1000) + 300 },
      "wrong-secret",
    );
    expect(await verifyAccessToken(token)).toBeNull();
  });

  it("rejects when SECRET_KEY is missing or token is malformed", async () => {
    delete process.env.SECRET_KEY;
    expect(await verifyAccessToken("a.b.c")).toBeNull();
    process.env.SECRET_KEY = "unit-test-secret";
    expect(await verifyAccessToken("not-a-jwt")).toBeNull();
  });
});
