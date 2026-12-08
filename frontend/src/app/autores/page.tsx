import { Autor } from "@/types";
import AutorList from "./AutorList";
import { getAutores } from "./action";

export const dynamic = "force-dynamic";

export default async function Home() {
  const autores: Autor[] = await getAutores();

  return <AutorList autoresInicio={autores} />;
}
