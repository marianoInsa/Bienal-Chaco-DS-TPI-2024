import { getEsculturasRandom } from "./actions";
import HomeClient from "./HomeClient";

export const dynamic = "force-dynamic";

export default async function Home() {
  const imageUrls = await getEsculturasRandom();
  return <HomeClient initialImages={imageUrls} />;
}
