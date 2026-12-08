import type { NextRequest } from "next/server";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";
type RouteContext = { params: Promise<{ path: string[] }> };

async function proxy(request: NextRequest, context: RouteContext) {
  const { path } = await context.params;
  const pathname = path.join("/");
  if (
    !/^(health|recordings(?:\/[A-Za-z0-9_-]+(?:\/(transcripts|regenerate))?)?)$/.test(
      pathname,
    )
  ) {
    return Response.json(
      { error: { code: "NOT_FOUND", message: "接口不存在。" } },
      { status: 404 },
    );
  }
  try {
    const target = new URL(
      `/api/${path.map(encodeURIComponent).join("/")}`,
      process.env.BACKEND_URL || "http://127.0.0.1:8012",
    );
    target.search = request.nextUrl.search;
    const headers = new Headers({ "Content-Type": "application/json" });
    const key = request.headers.get("Idempotency-Key");
    if (key) headers.set("Idempotency-Key", key);
    const response = await fetch(target, {
      method: request.method,
      headers,
      cache: "no-store",
      body: request.method === "GET" ? undefined : await request.text(),
      signal: AbortSignal.timeout(10000),
      redirect: "error",
    });
    return new Response(response.body, {
      status: response.status,
      headers: {
        "Content-Type":
          response.headers.get("Content-Type") || "application/json",
        "Cache-Control": "no-store",
      },
    });
  } catch {
    return Response.json(
      {
        error: {
          code: "BACKEND_UNAVAILABLE",
          message: "后端暂不可用，请先启动 Python API。",
        },
      },
      { status: 502 },
    );
  }
}
export const GET = proxy;
export const POST = proxy;
