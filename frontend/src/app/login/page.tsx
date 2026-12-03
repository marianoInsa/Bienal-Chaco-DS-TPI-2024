import LoginForm from "./LoginForm";

export default async function Page({
  searchParams,
}: {
  searchParams: { next?: string };
}) {
  return <LoginForm next={searchParams.next ?? ""} />;
}
