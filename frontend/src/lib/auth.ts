import { cookies } from "next/headers";
import { verifyAccessToken, type SessionUser } from "./jwt";

export async function getSessionUser(): Promise<SessionUser | null> {
  const token = cookies().get("access_token")?.value;
  return token ? verifyAccessToken(token) : null;
}

export async function getAuthHeaders(): Promise<Record<string, string>> {
  const token = cookies().get("access_token")?.value;
  return token ? { Authorization: `Bearer ${token}` } : {};
}
