"use server";

import { EsculturaPaginatedResponse } from "@/types";
import { unstable_cache } from "next/cache";
import { cookies } from "next/headers";
import { redirect } from "next/navigation";
import { getApiUrl } from "@/lib/api";

// Function to delete a cookie by its name
export async function deleteCookie() {
  const cookieStore = cookies();
  cookieStore.delete("access_token");
  redirect("/");
}

const fetchEsculturasRandom = unstable_cache(
  async (): Promise<string[]> => {
    try {
      const url = `${getApiUrl()}/obras?size=20`;
      const response = await fetch(url, {
        method: "GET",
        cache: "no-store",
        headers: {
          Accept: "application/json",
          "Content-Type": "application/json",
        },
      });

      if (!response.ok) {
        throw new Error(`Error ${response.status}: ${response.statusText}`);
      }
        const data: EsculturaPaginatedResponse = await response.json();
        const imageUrls = data.items.flatMap(obra => obra.imagenes.map(imagen => imagen.url));
        for (let i = imageUrls.length - 1; i > 0; i--) {
          const j = Math.floor(Math.random() * (i + 1));
          [imageUrls[i], imageUrls[j]] = [imageUrls[j], imageUrls[i]];
        }
        return imageUrls.slice(0, 20);
    } catch (error) {
      console.error("Error al obtener las esculturas:", error);
      throw error;
    }
  },
  ["esculturas-random"],
  { revalidate: 300, tags: ["esculturas"] },
);

export const getEsculturasRandom = async (): Promise<string[]> =>
  fetchEsculturasRandom();
  