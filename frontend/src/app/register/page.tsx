import { handleRegister } from "./actions";
import RegisterForm from "./RegisterForm";

export default async function Page({
  searchParams,
}: {
  searchParams: { next?: string };
}) {
  return <RegisterForm next={searchParams.next ?? ""} />;
}
