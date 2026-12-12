import { ResultsSkeleton } from "@/components/results-skeleton";
import Link from "next/link";
import { Suspense } from "react";
import { DecisionList } from "@/components/decision-list";
import { ExplainRule } from "@/components/explain-rule";
import { SiteShell } from "@/components/site-shell";
import { api, getByRef } from "@/lib/api";
import { rulePath, ruleSource, searchReference, sectionPath, sections } from "@/lib/rulebook";
import { ruleDetailSchema, rulePageSchema, type RuleDetail } from "@/lib/schemas";

export const metadata = {
  title: "Interactive Rulebook · StayOut",
  description: "Browse 2026 Formula 1 rules, guidance and the decisions that cite them.",
};

const headline = "font-display text-5xl font-extrabold italic sm:text-7xl";
const label = "font-mono text-xs tracking-widest uppercase";

export default function Page(props: PageProps<"/rulebook">) {
  return (
    <SiteShell rulebook>
      <div className="mt-10">
        <Suspense fallback={<ResultsSkeleton message="Loading rulebook…" />}>
          <Rulebook {...props} />
        </Suspense>
      </div>
    </SiteShell>
  );
}

async function Rulebook({ searchParams }: PageProps<"/rulebook">) {
  const params = await searchParams;
  const q = typeof params.q === "string" ? params.q.trim().slice(0, 120) : "";
  const explicit = typeof params.ref === "string" && params.ref;
  const citation = explicit || searchReference(q);
  if (citation) {
    const rule = citation.length <= 80 ? await getByRef("/rules/detail", citation, ruleDetailSchema) : null;
    if (rule || explicit) return <Article citation={citation} rule={rule} />;
    // An incomplete ID can still match several entries in the section index.
  }
  const section = typeof params.section === "string" && sections.has(params.section) ? params.section : "B";
  const { name, examples } = sections.get(section)!;
  const page = Number.isSafeInteger(Number(params.page)) && Number(params.page) > 0 ? Number(params.page) : 1;
  const result = await api.get<unknown>("/rules", { params: { section, q, page } });
  const { total, entries } = rulePageSchema.parse(result.data);
  const pages = Math.ceil(total / 25);
  return (
    <>
      <p className="race-label flex">2026 · FIA library</p>
      <h1 className={headline + " uppercase"}>Rulebook</h1>
      <div className="mt-8 grid items-start gap-8 lg:grid-cols-[17rem_1fr]">
        <nav aria-label="Rulebook sections" className="grid gap-1 max-lg:grid-cols-2">
          {[...sections].map(([code, { name }]) => (
            <div key={code} className="contents">
              {(code === "A" || code === "DSG") && <h2 className={label + " col-span-full py-2 text-faint"}>
                {code === "A" ? "Binding rules" : "Non-binding guidance"}
              </h2>}
              <Link href={sectionPath(code)} aria-current={code === section ? "page" : undefined}
                className="flex items-baseline gap-2 rounded-lg px-2 py-2.5 text-sm font-semibold text-foreground no-underline hover:bg-card aria-[current=page]:bg-button aria-[current=page]:text-white">
                <span className="w-8 shrink-0 font-mono text-xs">{code}</span>{name}
              </Link>
            </div>
          ))}
        </nav>
        <section className="min-w-0">
          <h2 className="text-2xl font-bold">{name}</h2>
          <p id="search-help" className="mt-1 text-sm text-muted-foreground">
            Enter an article ID from any section, or search this section by heading or exact phrase.
          </p>
          <form action="/rulebook" key={section + q} className="mt-4 flex gap-2">
            <input type="hidden" name="section" value={section} />
            <input type="search" name="q" defaultValue={q} maxLength={120} aria-label={`Find an article or search ${name}`} aria-describedby="search-help"
              placeholder={`e.g. ${examples[0]} or ${examples[1].toLowerCase()}`} className="min-w-0 flex-1 rounded-lg border bg-card px-3 py-3" />
            <button className="cursor-pointer rounded-lg bg-primary px-4 font-semibold text-white hover:bg-action-hover">Search</button>
          </form>
          <div className="mt-3 mb-6 flex flex-wrap items-center gap-2 text-sm">
            <span className="text-muted-foreground">Try</span>
            {examples.map(term => (
              <Link key={term} href={sectionPath(section, term)} prefetch={false}
                className="rounded-full border bg-card px-3 py-1 font-medium text-foreground no-underline hover:border-link hover:text-link">
                {term}
              </Link>
            ))}
          </div>
          <div className={label + " mb-3 flex justify-between text-faint"}>
            <span><span key={total} className="result-count inline-block">{total}</span> {total === 1 ? "entry" : "entries"}</span>
            {q && <Link href={sectionPath(section)}>Clear search</Link>}
          </div>
          {!entries.length ? (
            <p className="rounded-xl border bg-card p-5 wrap-anywhere">
              {q && !total ? <>No matches for “{q}” in {name}. Try fewer words or choose another section.</>
                : <>No entries on this page. <Link href={sectionPath(section)}>Browse {name}</Link></>}
            </p>
          ) : <ul key={JSON.stringify([section, q, page])} className="results-reveal divide-y overflow-hidden rounded-xl border bg-card">
            {entries.map(entry => (
              <li key={entry.ref}>
                <Link href={rulePath(entry.ref)} prefetch={false}
                  className="block p-5 text-foreground no-underline hover:bg-link-tint">
                  <span className="float-right text-link" aria-hidden>→</span>
                  <span className="font-mono text-sm font-bold text-link">{entry.ref}</span>
                  <span className="mt-1 block font-semibold">{entry.title || entry.part}</span>
                  <span className="mt-1 line-clamp-2 text-sm leading-relaxed text-muted-foreground">{entry.preview}{entry.preview.length === 160 && "…"}</span>
                </Link>
              </li>
            ))}
          </ul>}
          {pages > 1 && <nav aria-label="Article pages" className="mt-5 flex justify-between font-mono text-sm">
            <span>{page > 1 && <Link href={sectionPath(section, q, page - 1)}>← Previous</Link>}</span>
            {page} / {pages}
            <span>{page < pages && <Link href={sectionPath(section, q, page + 1)}>Next →</Link>}</span>
          </nav>}
        </section>
      </div>
    </>
  );
}

function Article({ citation, rule }: { citation: string; rule: RuleDetail | null }) {
  if (!rule) return <>
    <Link href="/rulebook">← Rulebook</Link>
    <h1 className="report-heading wrap-anywhere">{citation}</h1>
    <p>This article’s wording is unavailable in the 2026 archive. Check the original FIA document.</p>
  </>;
  const appendix = rule.ref.match(/^(APPENDIX [A-F]\d+)\.\d+$/)?.[1];
  const source = ruleSource(rule);
  const guidance = rule.doc_type === "guideline";
  return (
    <>
      <Link href={sectionPath(rule.section)}>← Rulebook · {sections.get(rule.section)?.name}</Link>
      <article key={citation} className="results-reveal mt-7 max-w-3xl">
        <p className={label + " mb-3"}><strong className={guidance ? "bg-[var(--flag)] px-2 py-1" : "text-link"}>
          {guidance ? "Non-binding guidance" : "Binding regulation"}
        </strong> · 2026</p>
        <h1 className={headline + " wrap-anywhere"}>{rule.ref}</h1>
        {citation !== rule.ref && <p className="mt-2 text-sm">Showing the archived source for {citation}.</p>}
        {appendix && <p className="mt-2 text-sm">
          This is an excerpt. <Link href={rulePath(appendix)}>Read the full appendix and see its citations →</Link>
        </p>}
        <p className="mt-4 font-mono text-xs text-faint">{rule.part}</p>
        <p className="mt-1 text-xl font-semibold">{rule.title}</p>
        <p className="my-5 text-sm text-muted-foreground">Latest archived issue {rule.issue}
          {rule.issue_date && ` · ${rule.issue_date}`}
          {!!rule.pages?.length && ` · p. ${rule.pages.join(", ")}`}
        </p>
        <ExplainRule key={rule.ref} article={rule.ref} />
        <h2 className="report-heading">FIA wording</h2>
        <div className="rounded-xl border bg-card">
          <div className="p-5 leading-7 whitespace-pre-line wrap-anywhere sm:p-7">{rule.text}</div>
          {source && (
            <div className="border-t border-line-soft px-5 py-4 sm:px-7">
              <a href={source} target="_blank" rel="noopener noreferrer" className="text-sm font-semibold">
                Open original FIA PDF{rule.pages?.[0] && ` · page ${rule.pages[0]}`} <span aria-hidden>↗</span>
              </a>
            </div>
          )}
        </div>
      </article>
      {rule.decisions.length > 0 ? (
        <section className="mt-10">
          <h2 className="report-heading">Decisions citing {rule.ref} · {rule.decisions.length}</h2>
          <p className="mb-4 text-sm text-muted-foreground">
            {!rule.ref.startsWith("APPENDIX ") && "Includes citations to lettered clauses. "}
            Earlier rulings may use a different issue.
          </p>
          <DecisionList decisions={rule.decisions} />
        </section>
      ) : (
        <p className="mt-5 text-sm text-muted-foreground">
          No archived stewards’ decisions are linked to this {appendix ? "excerpt" : "reference"}.
          {" "}<Link href="/decisions">Browse decisions →</Link>
        </p>
      )}
    </>
  );
}
