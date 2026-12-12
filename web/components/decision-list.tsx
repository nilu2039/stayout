import Link from "next/link";
import { decisionPath, incident, penalty } from "@/lib/decisions";
import type { DecisionSummary } from "@/lib/schemas";

export function DecisionList({ decisions }: { decisions: DecisionSummary[] }) {
  return (
    <div className="results-reveal overflow-hidden rounded-2xl border bg-card">
      <div className="decision-row bg-[#16191f] font-mono text-[11px] tracking-widest text-white uppercase" aria-hidden>
        <span>Event / Session</span><span>Driver / Team</span><span>Incident</span><span>Ruling</span>
      </div>
      <ul className="divide-y divide-line-soft">
        {decisions.map(d => (
          <li key={d.ref}>
            <Link href={decisionPath(d.ref)} prefetch={false}
              className="decision-row group/row text-sm text-foreground no-underline transition-colors hover:bg-muted focus-visible:-outline-offset-2">
              <span className="grid gap-1 max-lg:col-span-full max-lg:flex max-lg:flex-wrap max-lg:items-center max-lg:gap-x-2">
                <strong>{d.event.replace("Grand Prix", "GP")}</strong>
                <span className="font-mono text-xs text-faint">{d.session && `${d.session} · `}Doc {d.doc_number}</span>
              </span>
              <span className="grid gap-1 max-lg:col-span-full">
                <strong>{d.driver ?? (d.drivers.length > 1 ? `${d.drivers.length} drivers` : d.drivers[0] ?? "—")}</strong>
                {d.team && <span className="text-xs text-muted-foreground">{d.team}</span>}
              </span>
              <span className="text-pretty group-hover/row:text-link max-lg:col-span-full">
                {incident(d.title)}
                {d.has_replay && <span className="ml-2 inline-block font-mono text-[11px] text-link uppercase">▶ Replay</span>}
              </span>
              <span>
                <span className={`inline-block rounded-md px-2.5 py-1 text-xs font-semibold ${d.penalty_type === "none" ? "bg-accent" : "bg-link-tint text-link"}`}>
                  {penalty(d)}
                </span>
              </span>
              <span className="justify-self-end text-xl text-link transition-transform group-hover/row:translate-x-1" aria-hidden>→</span>
            </Link>
          </li>
        ))}
      </ul>
    </div>
  );
}
