import { rulePath } from "@/lib/rulebook";
import Link from "next/link";
import { AnswerText } from "@/components/answer-text";
import { articleChip } from "@/components/chips";
import { CitedDecision, Toggle } from "@/components/cited-decision";
import { LeadReplay } from "@/components/lead-replay";
import { ShareBar } from "@/components/share-bar";
import { Badge } from "@/components/ui/badge";
import { archivePath, label } from "@/lib/decisions";
import type { AskResponse } from "@/lib/schemas";

const FEW = 2; // For broad answers a single incident replay would be misleading.

/** Use counts from the API, which cover the full scope even when only a few decisions are cited. */
function Tally({ m }: { m: NonNullable<AskResponse["matching"]> }) {
  return (
    <dl className="tally" aria-label="Decision breakdown">
      <div>
        <dt>
          {m.filters ? (
            <Link href={archivePath(m.filters)} className="text-white underline" aria-label={`View all ${m.total} matching decisions`}>
              View matching decision{m.total === 1 ? "" : "s"} →
            </Link>
          ) : <>Matching decision{m.total === 1 ? "" : "s"} in 2026</>}
          {m.in_tables > 0 && <span className="block">{m.in_tables} multi-driver</span>}
        </dt>
        <dd>{m.total}</dd>
      </div>
      {Object.entries(m.by_penalty_type).map(([type, count]) => (
        <div key={type}>
          <dt>
            {m.filters ? (
              <Link href={archivePath({ ...m.filters, penalty: [type] })} className="text-white hover:underline" aria-label={`View ${count} · ${label(type)}`}>
                {label(type)} →
              </Link>
            ) : label(type)}
          </dt>
          <dd>{count}</dd>
        </div>
      ))}
    </dl>
  );
}

export function ReportTitle({ question }: { question: string }) {
  return (
    <h1 className={question.length > 115 ? "report-title long-question" : "report-title"} id="question-title">
      {question}
    </h1>
  );
}

export function AnswerCard({ data }: { data: AskResponse }) {
  const decisions = new Map(data.cited_decisions.map((d) => [d.ref, d]));
  const n = data.cited_decisions.length;
  const articles = data.cited_articles.length;
  return (
    <section className="rise" aria-live="polite" aria-labelledby="question-title">
      <ReportTitle question={data.question} />
      {data.matching && <Tally m={data.matching} />}
      <div className="report-body">
        <div className="verdict">
          <h2 className="report-heading">The ruling</h2>
          <AnswerText answer={data.answer} decisions={decisions} />
        </div>
        {(n > 0 || articles > 0) && (
          <aside aria-label="Evidence">
            {n > 0 && n <= FEW && <LeadReplay decisions={data.cited_decisions} />}
            <div className="sources">
              <h2 className="report-heading">FIA sources</h2>
              <Toggle
                open={n <= 3}
                label={`${n} decision${n === 1 ? "" : "s"} · ${articles} article${articles === 1 ? "" : "s"}`}
              >
                {n > 0 && (
                  <ul className="mt-3 grid gap-2">
                    {data.cited_decisions.map((d) => <CitedDecision key={d.ref} decision={d} />)}
                  </ul>
                )}
                {articles > 0 && (
                  <div className="mt-3 flex flex-wrap gap-1.5">
                    {data.cited_articles.map((a) => <Badge asChild key={a} className={articleChip}><Link href={rulePath(a)} prefetch={false}>{a}</Link></Badge>)}
                  </div>
                )}
              </Toggle>
            </div>
          </aside>
        )}
        <ShareBar question={data.question} id={data.id} />
      </div>
    </section>
  );
}
