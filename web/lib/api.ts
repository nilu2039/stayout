import axios from "axios";
import type { z } from "zod";
// relative with .ts so `node --test` (no path aliases) can load this file
import { askResponseSchema, decisionDetailSchema, decisionPageSchema, errorBodySchema, sharedQuestionSchema, type AskResponse } from "./schemas.ts";

/** Shared by server prefetch and browser requests. /ask goes directly from the browser for IP limits. */
export const api = axios.create({ baseURL: process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000" });

export async function askQuestion(question: string): Promise<AskResponse> {
  return askResponseSchema.parse((await api.post<unknown>("/ask", { question })).data);
}

/** The question behind a share link (`/s/<id>`); null for an unknown id. Fetched by the server for the page. */
export async function getSharedQuestion(id: string): Promise<string | null> {
  try {
    return sharedQuestionSchema.parse((await api.get<unknown>(`/questions/${encodeURIComponent(id)}`)).data).question;
  } catch (e) {
    if (axios.isAxiosError(e) && (e.response?.status === 404 || e.response?.status === 422)) return null;
    throw e;
  }
}

/** `GET path?ref=`, checked against `schema`; null when the decision has none (404). */
export async function getByRef<T>(path: string, ref: string, schema: z.ZodType<T>, signal?: AbortSignal): Promise<T | null> {
  try {
    return schema.parse((await api.get<unknown>(path, { params: { ref }, signal })).data);
  } catch (e) {
    if (axios.isAxiosError(e) && e.response?.status === 404) return null;
    throw e;
  }
}

export async function getDecisions(query: string, signal?: AbortSignal) {
  const response = await api.get<unknown>("/decisions", { params: new URLSearchParams(query), signal });
  return decisionPageSchema.parse(response.data);
}

export function getDecision(ref: string, signal?: AbortSignal) {
  return getByRef("/decisions/detail", ref, decisionDetailSchema, signal);
}

/** The API's error text for 429/503/422, else a generic message (500s are plain text). */
export function errorMessage(error: unknown): string {
  if (!axios.isAxiosError(error)) return "Something went wrong. Please try again later.";
  const status = error.response?.status;
  if (status === undefined) return "Could not reach the server. Please try again later.";
  const body = errorBodySchema.safeParse(error.response?.data);
  if ((status === 429 || status === 503) && body.success) {
    return `${body.data.detail[0].toUpperCase()}${body.data.detail.slice(1)}.`;
  }
  if (status === 422) return "Questions must be 3 to 500 characters.";
  return "Something went wrong. Please try again later.";
}
