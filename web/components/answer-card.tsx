import { AnswerText } from "@/components/answer-text";
import { articleChip } from "@/components/chips";
import { CitedDecision, Toggle } from "@/components/cited-decision";
import { LeadReplay } from "@/components/lead-replay";
import { ShareBar } from "@/components/share-bar";
import { Badge } from "@/components/ui/badge";
import type { AskResponse } from "@/lib/schemas";

const label = "font-mono text-xs tracking-widest uppercase";
const PENALTY = { none: "no penalty", unknown: "not extracted" } as Record<string, string>;
const FEW = 2; // up to this many cited decisions, the question is about one incident: open with its replay

/** The API's count of every matching decision, so totals never rest on the model's arithmetic. */
function Tally({ m }: { m: NonNullable<AskResponse["matching"]> }) {
  const parts = Object.entries(m.by_penalty_type).map(([k, n]) => `${n} ${PENALTY[k] ?? k.replaceAll("_", " ")}`);
  return (
    <p className={`${label} mt-3 text-muted-foreground`}>
      <span className="text-foreground">
        {m.total} matching decision{m.total === 1 ? "" : "s"} in 2026
      </span>
      {m.in_tables > 0 && ` (${m.in_tables} multi-driver)`} · {parts.join(" · ")}
    </p>
  );
}

/** Question, verdict, the cases, then every source folded away at the bottom. */
export function AnswerCard({ data }: { data: AskResponse }) {
  const decisions = new Map(data.cited_decisions.map((d) => [d.ref, d]));
  const n = data.cited_decisions.length;
  return (
    <section className="rise mt-10 overflow-hidden rounded-2xl border bg-card shadow-[0_30px_80px_-30px_rgb(0_0_0/0.9)]" aria-live="polite">
      <div className="kerb" aria-hidden />
      <div className="border-b px-6 pt-4 pb-5">
        <span className={`${label} flex items-center gap-2 text-flag`}>
          <span className="h-3 w-1 bg-flag" aria-hidden />
          Stewards&apos; verdict
        </span>
        <h2 className="mt-2 font-display text-[1.75rem] leading-tight font-bold italic">{data.question}</h2>
        {data.matching && <Tally m={data.matching} />}
      </div>
      {/* 2xl: text on the left, the replay and sources in a column on the right (rows: replay, sources, rest, share) */}
      <div className="p-6 2xl:grid 2xl:grid-cols-[minmax(0,1fr)_26rem] 2xl:grid-rows-[auto_auto_1fr_auto] 2xl:gap-x-8">
        <div className="2xl:col-start-2 2xl:row-start-1">
          {n <= FEW && <LeadReplay decisions={data.cited_decisions} />}
        </div>
        <div className="2xl:col-start-1 2xl:row-span-3 2xl:row-start-1">
          <AnswerText answer={data.answer} decisions={decisions} />
        </div>
        {(n > 0 || data.cited_articles.length > 0) && (
          <div className="mt-8 border-t pt-4 2xl:col-start-2 2xl:row-start-2 2xl:mt-0 2xl:border-t-0 2xl:pt-0">
            <Toggle
              open={n <= 3}
              label={`All sources · ${n} decision${n === 1 ? "" : "s"} · ${data.cited_articles.length} articles`}
            >
              {n > 0 && (
                <ul className="mt-3 grid gap-2">
                  {data.cited_decisions.map((d) => <CitedDecision key={d.ref} decision={d} />)}
                </ul>
              )}
              {data.cited_articles.length > 0 && (
                <div className="mt-3 flex flex-wrap gap-1.5">
                  {data.cited_articles.map((a) => <Badge key={a} className={articleChip}>{a}</Badge>)}
                </div>
              )}
            </Toggle>
          </div>
        )}
        <div className="2xl:col-start-1 2xl:row-start-4">
          <ShareBar question={data.question} id={data.id} />
        </div>
      </div>
    </section>
  );
}
