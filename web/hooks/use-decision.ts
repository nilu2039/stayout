import { useQuery } from "@tanstack/react-query";
import { decisionQuery } from "@/lib/decision-queries";

export function useDecision(ref: string) {
  return useQuery(decisionQuery(ref));
}
