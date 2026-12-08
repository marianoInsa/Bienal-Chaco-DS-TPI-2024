"use server";
import { Autor, AutorPaginatedResponse, EsculturaPaginatedResponse } from "@/types";
import { unstable_cache } from "next/cache";
import { getApiUrl } from "@/lib/api";

const fetchEventoByEdicion = unstable_cache(
  async (edicion: string) => {
    try {
      const response = await fetch(`${getApiUrl()}/eventos/${edicion}`, {
        method: "GET",
        headers: {
          "Content-Type": "application/json",
        },
        cache: "no-store",
      });

      if (!response.ok) {
        throw new Error(`Error: ${response.status}`);
      }

      const data = await response.json();
      return data;
    } catch (error) {
      console.error("Error al obtener el evento:", error);
      throw error;
    }
  },
  ["evento"],
  { revalidate: 300, tags: ["eventos"] },
);

export async function getEventoByEdicion(edicion: string) {
  return fetchEventoByEdicion(edicion);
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
        const shuffledUrls = imageUrls.sort(() => Math.random() - 0.5);
        return shuffledUrls.slice(0, 20);
    } catch (error) {
      console.error("Error al obtener las esculturas:", error);
      throw error;
    }
  },
  ["ediciones-esculturas-random"],
  { revalidate: 300, tags: ["esculturas"] },
);

export const getEsculturasRandom = async (): Promise<string[]> =>
  fetchEsculturasRandom();

const handleResponse = async (response: Response) => {
  if (!response.ok) {
    const errorData = await response.json();
    throw new Error(`Error: ${errorData.message || response.statusText}`);
  }
  return response.json();
};

const fetchRandomAutores = unstable_cache(
  async (pageNumber: number) => {
    try {
      const url = `${getApiUrl()}/autores?size=30`;
      const response = await fetch(url, {
        cache: "no-store",
        headers: {
          Accept: "application/json",
          "Content-Type": "application/json",
        },
      });
      const data = (await handleResponse(response)) as AutorPaginatedResponse;
      const selectedAutores = data.items.sort(() => Math.random() - 0.5).slice(0, 3);
      return selectedAutores;
    } catch (error) {
      console.error(error);
      throw new Error(`Error fetching authors: ${error}`);
    }
  },
  ["ediciones-autores-random"],
  { revalidate: 300, tags: ["autores"] },
);

export const getRandomAutores = async (pageNumber = 1) =>
  fetchRandomAutores(pageNumber);
