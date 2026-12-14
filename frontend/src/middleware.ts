import { NextResponse, type NextRequest } from "next/server";

const PROTECTED_PREFIXES = [
  "/dashboard",
  "/profile",
  "/resume",
  "/career",
  "/portfolio",
  "/interview",
  "/salary",
  "/learning",
  "/analytics",
  "/referral",
  "/billing",
  "/admin",
];

const SESSION_COOKIE_NAME = "careeros_has_session";

export function middleware(request: NextRequest) {
  const { pathname } = request.nextUrl;
  const isProtected = PROTECTED_PREFIXES.some(
    (prefix) => pathname === prefix || pathname.startsWith(`${prefix}/`),
  );

  if (!isProtected) {
    return NextResponse.next();
  }

  const hasSession = request.cookies.get(SESSION_COOKIE_NAME)?.value === "1";
  if (!hasSession) {
    const loginUrl = new URL("/login", request.url);
    loginUrl.searchParams.set("next", pathname);
    return NextResponse.redirect(loginUrl);
  }

  return NextResponse.next();
}

export const config = {
  matcher: [
    "/dashboard/:path*",
    "/profile/:path*",
    "/resume/:path*",
    "/career/:path*",
    "/portfolio/:path*",
    "/interview/:path*",
    "/salary/:path*",
    "/learning/:path*",
    "/analytics/:path*",
    "/referral/:path*",
    "/billing/:path*",
    "/admin/:path*",
  ],
};
