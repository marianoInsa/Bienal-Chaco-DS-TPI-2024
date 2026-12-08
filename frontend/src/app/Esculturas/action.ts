"use server";
import { EsculturaPaginatedResponse } from "@/types";
import { revalidateTag, unstable_cache } from "next/cache";
import { redirect } from "next/navigation";
import { getSessionUser, getAuthHeaders } from "@/lib/auth";
import { getApiUrl } from "@/lib/api";

const fetchEsculturas = unstable_cache(
  async (pageNumber: number): Promise<EsculturaPaginatedResponse> => {
    const url = `${getApiUrl()}/obras?page=${pageNumber}&size=50`;
    const response = await fetch(url, {
      method: "GET", // Cambiado a GET para mayor compatibilidad
      cache: "no-store",
      headers: {
        Accept: "application/json",
        "Content-Type": "application/json",
      },
    });
    if (!response.ok) {
      throw new Error(`Error ${response.status}: ${response.statusText}`);
    }

    return response.json();
  },
  ["esculturas"],
  { revalidate: 300, tags: ["esculturas"] },
);

export const getEsculturas = async (
  pageNumber = 1,
): Promise<EsculturaPaginatedResponse> => fetchEsculturas(pageNumber);

export const getQRToken = async (obraId: number) => {
  const url = `${getApiUrl()}/qr?obra_id=${obraId}`;
  const response = await fetch(url, {
    headers: await getAuthHeaders(),
    cache: "no-store",
  });

  if (!response.ok) {
    throw new Error(`Error ${response.status}: ${response.statusText}`);
  }

  return response.json();
};

export const getVote = async (
  esculturaId: number,
): Promise<{ rating: number } | null> => {
  try {
    const user = await getSessionUser();

    if (!user) {
      return null;
    }
    const url = `${getApiUrl()}/votos/${user.id}/${esculturaId}`;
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
    console.error("Error detallado:", error);
    return null;
  }
};

export const postVote = async (
  esculturaId: number,
  rating: number,
  qrToken?: string,
): Promise<any> => {
  const user = await getSessionUser();

  if (!user) {
    if (qrToken) {
      redirect(`/login?next=${encodeURIComponent(`/Esculturas/${esculturaId}/${qrToken}`)}`);
    }
    redirect("/login");
  }

  try {
    const url = `${getApiUrl()}/votos`;
    const body: Record<string, unknown> = {
      usuario_id: user.id,
      obra_id: esculturaId,
      estrellas: rating,
    };
    if (qrToken) {
      body.qr_token = qrToken;
    }
    const response = await fetch(url, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        ...(await getAuthHeaders()),
      },
      body: JSON.stringify(body),
    });

    if (!response.ok) {
      throw new Error("Error al enviar el voto");
    }

    revalidateTag("esculturas");
    return await response.json();
  } catch (error) {
    console.error("Error:", error);
    throw error;
  }
};
