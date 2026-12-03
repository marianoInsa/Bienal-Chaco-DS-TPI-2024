export type SessionUser = {
  id: number;
  rol: "votante" | "admin" | "visualizadorQR";
  correo: string;
};

export async function verifyAccessToken(token: string): Promise<SessionUser | null> {
  const secret = process.env.SECRET_KEY;
  if (!secret) return null;
  const parts = token.split(".");
  if (parts.length !== 3) return null;
  const [header, payload, signature] = parts;

  const decode = (value: string) => {
    const base64 = value.replace(/-/g, "+").replace(/_/g, "/");
    const padded = base64.padEnd(base64.length + ((4 - (base64.length % 4)) % 4), "=");
    return Uint8Array.from(atob(padded), (c) => c.charCodeAt(0));
  };

  try {
    const key = await crypto.subtle.importKey(
      "raw",
      new TextEncoder().encode(secret),
      { name: "HMAC", hash: "SHA-256" },
      false,
      ["verify"],
    );
    const valid = await crypto.subtle.verify(
      "HMAC",
      key,
      decode(signature),
      new TextEncoder().encode(`${header}.${payload}`),
    );
    if (!valid) return null;
    const data = JSON.parse(new TextDecoder().decode(decode(payload)));
    if (typeof data.exp === "number" && data.exp * 1000 <= Date.now()) return null;
    if (typeof data.id !== "number" || typeof data.rol !== "string") return null;
    return { id: data.id, rol: data.rol, correo: data.sub };
  } catch {
    return null;
  }
}
