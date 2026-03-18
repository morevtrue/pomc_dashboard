import { NextRequest, NextResponse } from "next/server";

const BACKEND_URL = process.env.BACKEND_URL?.trim() || "http://localhost:8000";

function backendReviewsUrl(req: NextRequest) {
  const url = new URL(req.url);
  const target = new URL("/api/reviews", BACKEND_URL);
  // Пробрасываем только параметры пагинации
  const page = url.searchParams.get("page");
  const pageSize = url.searchParams.get("page_size");
  if (page) target.searchParams.set("page", page);
  if (pageSize) target.searchParams.set("page_size", pageSize);
  return target.toString();
}

export async function GET(req: NextRequest) {
  const res = await fetch(backendReviewsUrl(req), {
    method: "GET",
    headers: { Accept: "application/json" },
    cache: "no-store",
  });
  
  const text = await res.text();
  return new NextResponse(text, {
    status: res.status,
    headers: { "Content-Type": "application/json; charset=utf-8" },
  });
}

export async function POST(req: NextRequest) {
  const body = await req.text();
  const res = await fetch(new URL("/api/reviews", BACKEND_URL).toString(), {
    method: "POST",
    headers: { "Content-Type": "application/json; charset=utf-8", Accept: "application/json" },
    body,
    cache: "no-store",
  });
  const text = await res.text();
  return new NextResponse(text, {
    status: res.status,
    headers: { "Content-Type": "application/json; charset=utf-8" },
  });
}

