import { queryOptions } from "@tanstack/react-query";
import { getDecision, getDecisions } from "./api.ts";
import { archiveQuery, type Filters } from "./decisions.ts";

// Server prefetch and browser hooks must use identical keys to reuse hydrated data.
const staleTime = 5 * 60 * 1000;

export function decisionsQuery(filters: Filters, page: number) {
  const query = archiveQuery(filters, page).toString();
  return queryOptions({
    queryKey: ["/decisions", query],
    queryFn: ({ signal }) => getDecisions(query, signal),
    staleTime,
    retry: 1,
  });
}

export function decisionQuery(ref: string) {
  return queryOptions({
    queryKey: ["/decisions/detail", ref],
    queryFn: ({ signal }) => getDecision(ref, signal),
    staleTime,
    retry: 1,
  });
}
