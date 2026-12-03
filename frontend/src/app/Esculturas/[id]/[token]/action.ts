// acá va el fetch de las esculturas
"use server";
import { Escultura } from "@/types";
import { getSessionUser, getAuthHeaders } from "@/lib/auth";

export async function getUser() {
  return getSessionUser();
}

export const getEsculturaId = async (id: string) => {
  try {
    const url = `${process.env.NEXT_PUBLIC_API}/obras/${id}`;
    const response = await fetch(url);
    const data = (await response.json()) as Escultura;
    return data;
  } catch (error: unknown) {
    console.error(error);
    throw new Error(`Error: ${error}`);
  }
};

export const isValidQRToken = async (token: string, obraId: string) => {
  const url = `${process.env.NEXT_PUBLIC_API}/qr/verify?token=${encodeURIComponent(token)}&obra_id=${encodeURIComponent(obraId)}`;
  const response = await fetch(url, { cache: "no-store" });
  if (!response?.ok) {
    // Invalid/forged QR token: treat as expired, never as valid.
    return true;
  }
  const data = await response.json();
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
