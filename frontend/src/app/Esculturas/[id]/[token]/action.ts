// acá va el fetch de las esculturas
"use server";
import { Escultura } from "@/types";
import { redirect } from "next/navigation";
import { getSessionUser, getAuthHeaders } from "@/lib/auth";

export async function getUser() {
  return getSessionUser();
}

export const getEsculturaId = async (id: string) => {
  try {
    const url = `${process.env.NEXT_PUBLIC_API}/obras/${id}`;
    const response = await fetch(url);
    const data = (await response.json()) as Escultura;
    console.log(data);
    return data;
  } catch (error: unknown) {
    console.error(error);
    throw new Error(`Error: ${error}`);
  }
};

export const isValidQRToken = async (token: string) => {
  const url = `${process.env.NEXT_PUBLIC_API}/qr/verify?token=${encodeURIComponent(token)}`;
  const response = await fetch(url, { cache: "no-store" });
  if (!response?.ok) {
    // Invalid/forged QR token: treat as expired, never as valid.
    return true;
  }
  const data = await response.json();
  console.log("EL DATA", data);
  return data?.expirado;
};

export const getVote = async (esculturaId: number) => {
  try {
    const user = await getSessionUser();

    if (!user) {
      return null;
    }
    const url = `${process.env.NEXT_PUBLIC_API}/votos/${user.id}/${esculturaId}`;
    const response = await fetch(url, {
      headers: await getAuthHeaders(),
    });

    if (!response.ok) {
      if (response.status === 404) {
        return null;
      }
      throw new Error(`Error ${response.status}: ${response.statusText}`);
    }

    const data = await response.json();
    return {
      rating: data.estrellas,
    };
  } catch (error) {
    return null;
  }
};

export const postVote = async (esculturaId: number, rating: number) => {
  const user = await getSessionUser();

  if (!user) {
    redirect("/login");
  }

  try {
    const url = `${process.env.NEXT_PUBLIC_API}/votos`;
    const response = await fetch(url, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        ...(await getAuthHeaders()),
      },
      body: JSON.stringify({
        usuario_id: user.id,
        obra_id: esculturaId, // Agregamos el ID de la escultura
        estrellas: rating,
      }),
    });

    if (!response.ok) {
      throw new Error("Error al enviar el voto");
    }

    return await response.json();
  } catch (error) {
    console.error("Error:", error);
    throw error;
  }
};
