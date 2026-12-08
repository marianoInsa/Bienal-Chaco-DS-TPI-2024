import { getEsculturaId, getVote, isValidQRToken } from "./action";
import ObraCard from "./obraCard";

export const dynamic = "force-dynamic";

export default async function EsculturaId({
  params,
}: {
  params: { token: string; id: string };
}) {
  const { token, id } = params;
  const isQRExpired = await isValidQRToken(token, id);

  if (isQRExpired) return <h1>El QR expiro</h1>;

  const escultura = await getEsculturaId(id);
  const vote = await getVote(escultura.id);
  return <ObraCard escultura={escultura} vote={vote} token={token} />;
}
