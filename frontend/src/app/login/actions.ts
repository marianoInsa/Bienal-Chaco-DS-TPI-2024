"use server";
import { redirect } from "next/navigation";
import { cookies } from "next/headers";
import { getApiUrl } from "@/lib/api";

export const handleGoogleLogin = async () => {
  try {
    return {
      url: `/api/auth/signin/google?callbackUrl=${encodeURIComponent(process.env.NEXTAUTH_URL || "http://localhost:3000")}`,
    };
  } catch (error) {
    console.error("Error en login de Google:", error);
    throw error;
  }
};

// manejo de login normal
export async function handleLogin(
  prevState: { error: string },
  data: FormData,
): Promise<{ error: string }> {
  const next = data.get("next");
  const correo = data.get("correo");
  const contrasenia_hasheada = data.get("contrasenia_hasheada");

  const endpoint = `${getApiUrl()}/login`;
  let accessToken: string | undefined;
  let rol: string | undefined;

  try {
    const response = await fetch(endpoint, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({ correo, contrasenia_hasheada }),
    });
    if (!response.ok) {
      return { error: "Correo o contraseña incorrectos." };
    }
    const respData = await response.json();
    accessToken = respData.token.access_token;
    rol = respData.user.rol;
  } catch {
    return { error: "Correo o contraseña incorrectos." };
  }

  if (!accessToken) return { error: "Correo o contraseña incorrectos." };

  cookies().set("access_token", accessToken, {
    httpOnly: true,
    sameSite: "lax",
    secure: process.env.NODE_ENV === "production",
    path: "/",
    maxAge: 60 * 60,
  });

  let safeNext: string | null = null;
  if (
    typeof next === "string" &&
    !next.includes("\\") &&
    next.startsWith("/") &&
    !next.startsWith("//") &&
    next !== "/login" &&
    next !== "/register"
  ) {
    safeNext = next;
  }

  redirect(safeNext ?? (rol === "admin" ? "/admin" : "/"));
}
