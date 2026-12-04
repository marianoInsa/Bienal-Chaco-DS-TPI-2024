"use server";

import { redirect } from "next/navigation";
import { cookies } from "next/headers";
import { getApiUrl } from "@/lib/api";

function sanitizeNext(raw: unknown): string | null {
  if (typeof raw !== "string") return null;
  if (!raw.startsWith("/") || raw.startsWith("//") || raw.includes("\\"))
    return null;
  if (raw === "/login" || raw === "/register") return null;
  return raw;
}

export async function handleRegister(
  prevState: { error: string },
  data: FormData,
): Promise<{ error: string }> {
  const next = sanitizeNext(data.get("next"));

  const formData = {
    nombre: data.get("nombre"),
    apellido: data.get("apellido"),
    correo: data.get("correo"),
    contrasenia_hasheada: data.get("contrasenia_hasheada"),
    rol: "votante",
  };

  const endpoint = `${getApiUrl()}/register`;

  let accessToken: string | undefined;

  try {
    const response = await fetch(endpoint, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(formData),
    });

    if (!response.ok) {
      let msg = "No se pudo crear la cuenta.";
      try {
        const errData = await response.json();
        const backendMsg = errData?.detail ?? errData?.message;
        if (typeof backendMsg === "string" && backendMsg.length > 0) {
          msg = backendMsg;
        }
      } catch {
        /* ignore parse error */
      }
      return { error: msg };
    }

    const respData = await response.json();
    accessToken = respData.token?.access_token;
  } catch {
    return { error: "No se pudo crear la cuenta." };
  }

  if (!accessToken) {
    return { error: "No se pudo crear la cuenta." };
  }

  cookies().set("access_token", accessToken, {
    httpOnly: true,
    sameSite: "lax",
    secure: process.env.NODE_ENV === "production",
    path: "/",
    maxAge: 60 * 60,
  });

  redirect(next ?? "/");
}
