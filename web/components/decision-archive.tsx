"use client";

import { ResultsSkeleton } from "@/components/results-skeleton";
import { useSearchParams } from "next/navigation";
import { ArchiveLink, DecisionFilters, ExplorerTitle } from "@/components/decision-filters";
import { DecisionList } from "@/components/decision-list";
import { useDecisions } from "@/hooks/use-decisions";
import { archivePath, readFilters } from "@/lib/decisions";

export function DecisionArchive() {
  const search = useSearchParams();
  const { filters, page } = readFilters(search);
  const { data, isPlaceholderData, isError, refetch } = useDecisions(filters, page);
  if (!data) {
    return (
      <>
        <ExplorerTitle />
        {isError ? (
          <button className="edit-question mt-7" onClick={() => refetch()}>Couldn’t load decisions. Try again</button>
        ) : <ResultsSkeleton message="Loading decisions…" />}
      </>
    );
  }
  // Choices are archive-wide. Never present the previous query’s totals as current.
  const controls = <DecisionFilters filters={filters} choices={data.choices} />;
  if (isPlaceholderData) {
    return <>{controls}<ResultsSkeleton message="Updating results…" /></>;
  }
  const { total, limit, decisions } = data;
  const pages = Math.ceil(total / limit);
  return (
    <>
      {controls}
      <div className="mt-9 mb-4 flex items-center justify-between gap-4">
        <h2 className="font-display text-3xl font-bold uppercase italic" aria-live="polite">
          <span key={total} className="result-count inline-block text-link">{total}</span> decision{total !== 1 && "s"}
        </h2>
        {decisions.length > 0 && (
          <span className="font-mono text-xs text-faint">{(page - 1) * limit + 1}–{(page - 1) * limit + decisions.length} · Newest first</span>
        )}
      </div>
      {decisions.length > 0 ? <DecisionList decisions={decisions} /> : (
        <div className="results-reveal rounded-xl border bg-card p-8 text-center">
          <p className="mb-3 font-medium">{total ? "This page is out of range." : "No decisions match these filters."}</p>
          <ArchiveLink href={total ? archivePath(filters) : "/decisions"}>{total ? "Go to the first page" : "Clear filters and search"}</ArchiveLink>
        </div>
      )}
      {pages > 1 && page <= pages && (
        <nav className="mt-6 grid grid-cols-3 items-center text-sm font-semibold" aria-label="Decision pages">
          {page > 1 && <ArchiveLink href={archivePath(filters, page - 1)}>← Previous</ArchiveLink>}
          <span className="col-start-2 text-center font-mono text-xs">Page {page} of {pages}</span>
          {page < pages && <ArchiveLink className="justify-self-end" href={archivePath(filters, page + 1)}>Next →</ArchiveLink>}
        </nav>
      )}
    </>
  );
}
