"use client";

import { useQueries } from "@tanstack/react-query";
import { ReplayPlayer } from "@/components/replay-player";
import { getByRef } from "@/lib/api";
import { replaySchema, type CitedDecision } from "@/lib/schemas";
import { track } from "@/lib/analytics";

/** The first cited decision that has an incident replay, shown in the evidence column.
 * Same query keys as `useByRef("/replay", ...)`, so the decision list below reuses these fetches. */
export function LeadReplay({ decisions }: { decisions: CitedDecision[] }) {
  const results = useQueries({
    queries: decisions.map((d) => ({
      queryKey: ["/replay", d.ref],
      queryFn: () => getByRef("/replay", d.ref, replaySchema),
      staleTime: Infinity,
      retry: 1,
    })),
  });
  // wait for earlier decisions to settle so the shown replay doesn't swap once they arrive
  const i = results.findIndex((r) => r.isPending || r.data);
  const replay = results[i]?.data;
  if (!replay) return null;
  const d = decisions[i];
  return (
    <div className="incident-player">
      <h2 className="report-heading">Incident replay</h2>
      <p className="flex flex-wrap items-baseline gap-x-2 gap-y-1 text-sm">
        {d.url ? (
          <a
            className="font-mono text-xs text-foreground"
            href={d.url}
            target="_blank"
            rel="noreferrer"
            onClick={() => track("decision_reference_opened", { placement: "lead_replay" })}
          >
            {d.ref} ↗
          </a>
        ) : d.ref}
        {d.title && <span className="text-muted-foreground">{d.title}</span>}
      </p>
      <ReplayPlayer data={replay} />
    </div>
  );
}
