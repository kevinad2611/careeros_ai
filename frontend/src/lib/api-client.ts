import type { ZodType, ZodTypeDef } from "zod";
import { clearAuthSession, getAccessToken, setAuthSession } from "@/features/auth/session";
import type { ApiErrorResponse, ApiResponse } from "@/types/api";

const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000/api/v1";

export class ApiClientError extends Error {
  readonly status: number;
  readonly code: string;
  readonly requestId: string;

  constructor(status: number, code: string, message: string, requestId: string) {
    super(message);
    this.name = "ApiClientError";
    this.status = status;
    this.code = code;
    this.requestId = requestId;
  }
}

export interface RequestOptions<T> extends Omit<RequestInit, "body"> {
  body?: unknown;
  accessToken?: string;
  schema?: ZodType<T, ZodTypeDef, unknown>;
  skipAuthRefresh?: boolean;
}

let inFlightRefresh: Promise<string | null> | null = null;

async function tryRefreshAccessToken(): Promise<string | null> {
  if (inFlightRefresh) {
    return inFlightRefresh;
  }
  inFlightRefresh = (async () => {
    try {
      const response = await fetch(`${API_BASE_URL}/auth/refresh`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({}),
        credentials: "include",
      });
      if (!response.ok) {
        clearAuthSession();
        return null;
      }
      const payload = (await response.json()) as ApiResponse<{ access_token?: string }>;
      const nextToken = payload?.data?.access_token ?? null;
      if (nextToken) {
        setAuthSession(nextToken);
      }
      return nextToken;
    } catch {
      clearAuthSession();
      return null;
    } finally {
      inFlightRefresh = null;
    }
  })();

  return inFlightRefresh;
}

async function executeFetch(
  path: string,
  options: {
    body?: unknown;
    accessToken?: string | null;
    headers?: HeadersInit;
    rest: Omit<RequestInit, "body" | "headers">;
  },
): Promise<Response> {
  const { body, accessToken, headers, rest } = options;
  const isFormData = typeof FormData !== "undefined" && body instanceof FormData;

  const requestHeaders = new Headers(headers);
  if (!isFormData && body !== undefined) {
    requestHeaders.set("Content-Type", "application/json");
  }
  if (accessToken) {
    requestHeaders.set("Authorization", `Bearer ${accessToken}`);
  }

  return fetch(`${API_BASE_URL}${path}`, {
    ...rest,
    headers: requestHeaders,
    body: isFormData
      ? body
      : body !== undefined
        ? JSON.stringify(body)
        : undefined,
    credentials: "include",
  });
}

function isTokenExpiredOrMissing(token: string | null | undefined): boolean {
  if (!token) return true;
  try {
    const parts = token.split(".");
    if (parts.length !== 3 || !parts[1]) return false;
    const base64 = parts[1].replace(/-/g, "+").replace(/_/g, "/");
    const payload = JSON.parse(atob(base64)) as { exp?: number };
    if (typeof payload.exp !== "number") return false;
    return payload.exp * 1000 <= Date.now() + 15_000;
  } catch {
    return false;
  }
}

export async function apiRequest<T>(
  path: string,
  options: RequestOptions<T> = {},
): Promise<ApiResponse<T>> {
  const { body, accessToken, schema, skipAuthRefresh = false, headers, ...rest } = options;
  let tokenToUse = accessToken ?? getAccessToken();

  // Proactive single-flight refresh prevents N parallel 401 console errors on expired tokens
  if (
    !accessToken &&
    !skipAuthRefresh &&
    !path.startsWith("/auth/") &&
    typeof window !== "undefined" &&
    isTokenExpiredOrMissing(tokenToUse)
  ) {
    const refreshed = await tryRefreshAccessToken();
    if (refreshed) {
      tokenToUse = refreshed;
    }
  }

  let response = await executeFetch(path, {
    body,
    accessToken: tokenToUse,
    headers,
    rest,
  });

  if (response.status === 401 && !skipAuthRefresh && !path.startsWith("/auth/")) {
    const refreshedToken = await tryRefreshAccessToken();
    if (refreshedToken) {
      response = await executeFetch(path, {
        body,
        accessToken: refreshedToken,
        headers,
        rest,
      });
    }
  }

  const payload: unknown = await response.json().catch(() => null);

  if (!response.ok) {
    const errPayload = payload as ApiErrorResponse | null;
    throw new ApiClientError(
      response.status,
      errPayload?.error?.code ?? "HTTP_ERROR",
      errPayload?.error?.message ?? "Yêu cầu không thành công.",
      errPayload?.request_id ?? "unknown",
    );
  }

  const envelope = payload as ApiResponse<unknown>;
  const parsedData = schema ? schema.parse(envelope.data) : (envelope.data as T);

  return {
    data: parsedData,
    meta: envelope.meta,
  };
}
