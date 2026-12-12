import { keepPreviousData, useQuery } from "@tanstack/react-query";
import { decisionsQuery } from "@/lib/decision-queries";
import type { Filters } from "@/lib/decisions";

export function useDecisions(filters: Filters, page: number) {
  return useQuery({ ...decisionsQuery(filters, page), placeholderData: keepPreviousData });
}
