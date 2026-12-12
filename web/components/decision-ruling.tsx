"use client";

import { rulePath } from "@/lib/rulebook";
import Link from "next/link";
import { DecisionList } from "@/components/decision-list";
import { LeadReplay } from "@/components/lead-replay";
import { useDecision } from "@/hooks/use-decision";
import { archivePath, incident, label } from "@/lib/decisions";

export function DecisionRuling({ decisionRef }: { decisionRef: string }) {
  const { data: d, isPending, isError, refetch } = useDecision(decisionRef);
  if (isPending) return <p role="status">Loading ruling…</p>;
  if (isError && !d) return <button className="edit-question" onClick={() => refetch()}>Retry loading ruling</button>;
  if (!d) return <h1 className="report-heading">Decision not found</h1>;
  const drivers = d.drivers.length ? d.drivers : d.driver ? [d.driver] : [];
  return (
    <>
      <p className="race-label flex flex-wrap">{d.ref.split("/")[0]} · {d.event} · Doc {d.doc_number}</p>
      <h1 className="report-title">{d.driver && <span className="block text-headline">{d.driver}</span>}{incident(d.title)}</h1>
      <div className="flex flex-wrap items-center gap-x-4 gap-y-2 border-y py-4 text-sm font-medium">
        {d.date && <time dateTime={d.date}>{new Date(d.date).toLocaleDateString("en-GB", { dateStyle: "long", timeZone: "UTC" })}</time>}
        {d.session && <Link href={archivePath({ session: [d.session], event: [d.event] })}>{d.session}</Link>}
        {d.team && <Link href={archivePath({ team: [d.team] })}>{d.team}</Link>}
        {d.offence_type && <Link href={archivePath({ offence: [d.offence_type] })}>{label(d.offence_type)}</Link>}
        <a className="rounded-lg bg-button px-4 py-2 font-semibold text-white hover:bg-action-hover sm:ml-auto"
          href={d.url} target="_blank" rel="noreferrer">FIA document (PDF) ↗</a>
      </div>
      <div className="report-body">
        <div className="verdict">
          <h2 className="report-heading">The ruling</h2>
          <p className="text-xl leading-relaxed font-semibold whitespace-pre-line">{d.decision ?? "See the original FIA document for the full ruling."}</p>
          {!!d.penalty_points && <p className="mt-3 font-mono text-sm text-link">{d.penalty_points} penalty point{d.penalty_points !== 1 && "s"}</p>}
          {drivers.length > 0 && (
            <div className="mt-5 flex flex-wrap gap-2">
              {drivers.map(driver => (
                <Link key={driver} href={archivePath({ driver: [driver] })} className="rounded-md border bg-card px-2.5 py-1 text-sm hover:border-link">
                  {driver} →
                </Link>
              ))}
            </div>
          )}
          {d.reasons && (
            <>
              <h2 className="report-heading mt-9">Stewards’ reasons</h2>
              {d.reasons.split(/(?<=[.!?])\n+/).map((text, i) => <p key={i} className="mb-4 leading-relaxed">{text}</p>)}
            </>
          )}
        </div>
        <aside>
          {d.has_replay && <LeadReplay decisions={[{ ref: d.ref, url: d.url, title: d.title }]} />}
          <h2 className="report-heading">Articles cited</h2>
          {!d.articles.length && <p className="text-sm text-muted-foreground">No article references extracted. Check the FIA document.</p>}
          {d.articles.map(({ ref, source }) => source ? (
            <div key={ref} className="mb-2 rounded-xl border bg-card p-4">
              <Link href={rulePath(ref)} className="font-mono text-sm font-semibold">{ref} →</Link>
              <details className="mt-2">
                <summary className="cursor-pointer text-sm">Show wording</summary>
                <p className="my-3 font-mono text-xs text-muted-foreground">
                  {source.doc_type === "guideline" ? "Guidance" : "Regulation"} · {source.ref} · Issue {source.issue}
                  {!!source.pages?.length && ` · p. ${source.pages.join(", ")}`}
                </p>
                <p className="text-sm leading-relaxed whitespace-pre-line">{source.text}</p>
              </details>
            </div>
          ) : (
            <div key={ref} className="mb-2 rounded-xl border bg-card p-4 text-sm">
              <strong className="font-mono">{ref}</strong>
              <p className="mt-1 text-muted-foreground">Article text unavailable in this archive.</p>
            </div>
          ))}
        </aside>
      </div>
      {d.similar.length > 0 && (
        <section className="mt-12">
          <h2 className="report-heading">Similar incidents</h2>
          <DecisionList decisions={d.similar} />
        </section>
      )}
    </>
  );
}
