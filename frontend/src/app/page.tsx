import { getEsculturasRandom, getLatestEdition } from "./actions";
import HomeClient from "./HomeClient";

export const dynamic = "force-dynamic";

export default async function Home() {
  const [imageUrls, edition] = await Promise.all([
    getEsculturasRandom(),
    getLatestEdition(),
  ]);
  return <HomeClient initialImages={imageUrls} edition={edition} />;
}
