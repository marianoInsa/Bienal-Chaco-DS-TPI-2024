// middleware.ts
import { NextRequest, NextResponse } from "next/server";
import { verifyAccessToken } from "@/lib/jwt";

export async function middleware(req: NextRequest) {
  const path = req.nextUrl.pathname;
  const isAdminRoute = path.startsWith("/admin");

  if (!isAdminRoute) {
    return NextResponse.next();
  }

  const token = req.cookies.get("access_token")?.value;
  const user = token ? await verifyAccessToken(token) : null;
  const loginUrl = new URL("/login", req.nextUrl.origin);

  if (!user) {
    return NextResponse.redirect(loginUrl);
  }

  if (user.rol !== "admin") {
    return NextResponse.redirect(loginUrl);
  }

  return NextResponse.next();
}

export const config = {
  matcher: ["/admin/:path*"],
};
