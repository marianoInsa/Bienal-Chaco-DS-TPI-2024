import type { Metadata } from "next";
import { Inter, Libre_Baskerville } from "next/font/google";
import "./globals.css";
import Nav from "@/components/ui/nav";
import { cookies } from "next/headers";
import { getSessionUser } from "@/lib/auth";

const inter = Inter({ subsets: ["latin"] });
const libre = Libre_Baskerville({
  subsets: ["latin"],
  weight: ["400", "700"],
  style: ["normal", "italic"],
  variable: "--font-libre",
});

export const metadata: Metadata = {
  title: "Bienal Internacional de Escultura del Chaco",
  description: "Catálogo, archivo y votación de la Bienal de Escultura del Chaco",
};

export default async function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  const cookieStore = cookies();
  const accessToken = cookieStore.get("access_token");
  const sessionUser = await getSessionUser();
  return (
    <html lang="es">
      <body className={`${inter.className} ${libre.variable} min-h-screen bg-transparent`}>
        <Nav cookieData={accessToken} user={sessionUser} />
        <main>{children}</main>
      </body>
    </html>
  );
}
