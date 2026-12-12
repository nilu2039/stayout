"use client";

import type { ComponentProps } from "react";
import Link from "next/link";
import { archivePath, filterNames, label, type Filters } from "@/lib/decisions";
import type { DecisionPage } from "@/lib/schemas";

/** Preserve real links for sharing while letting React Query handle in-place navigation. */
export function ArchiveLink({ href, scroll = true, ...props }: ComponentProps<typeof Link> & { href: string }) {
  return (
    <Link {...props} href={href} prefetch={false} onNavigate={event => {
      event.preventDefault();
      window.history.pushState(null, "", href);
      if (scroll) window.scrollTo(0, 0);
    }} />
  );
}

export function ExplorerTitle() {
  return (
    <h1 className="font-display text-[clamp(2.6rem,7vw,5rem)] leading-[.92] font-extrabold tracking-tight uppercase italic">
      Decisions <span className="text-primary">Explorer</span>
    </h1>
  );
}

export function DecisionFilters({ choices, filters }: { choices: DecisionPage["choices"]; filters: Filters }) {
  function apply(form: HTMLFormElement) {
    const data = new FormData(form);
    const next: Filters = {};
    for (const key of filterNames) {
      const value = data.get(key);
      // A report can cover several drivers, events or offences. Keep that union until explicitly changed.
      if (value === "*") next[key] = filters[key];
      else if (value) next[key] = [String(value)];
    }
    const q = String(data.get("q") ?? "").trim();
    if (q) next.q = [q];
    window.history.pushState(null, "", archivePath(next));
  }

  return (
    <form role="search" aria-label="Search decisions"
      onSubmit={e => { e.preventDefault(); apply(e.currentTarget); }}>
      <div className="mb-7 flex flex-wrap items-end justify-between gap-6">
        <ExplorerTitle />
        <div className="flex w-full rounded-xl border bg-card p-1 shadow-xs lg:w-96">
          <input type="search" name="q" defaultValue={filters.q?.[0]} maxLength={120}
            placeholder="Search rulings and reasons" aria-label="Keywords" className="min-w-0 flex-1 rounded-lg px-3 text-sm" />
          <button className="cursor-pointer rounded-lg bg-foreground px-5 py-2 font-display text-lg font-bold text-white uppercase italic hover:bg-link">Search</button>
        </div>
      </div>
      <div className="grid grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-6">
        {filterNames.map(key => {
          const selected = filters[key] ?? [];
          const multi = selected.length > 1;
          return (
            <label key={key} className="min-w-0">
              <span className="block pb-1.5 font-mono text-[11px] font-semibold tracking-widest text-muted-foreground uppercase">{key}</span>
              <select name={key} defaultValue={multi ? "*" : selected[0] ?? ""}
                onChange={e => apply(e.currentTarget.form!)}
                className={`h-11 w-full cursor-pointer truncate rounded-lg border px-2 text-sm font-medium focus-visible:outline-2 focus-visible:outline-link ${selected.length ? "border-link bg-link-tint text-link" : "bg-card"}`}>
                <option value="">All {key === "penalty" ? "penalties" : key + "s"}</option>
                {multi && <option value="*">{selected.length} selected</option>}
                {[...new Set([...choices[key], ...selected])].map(v => <option key={v} value={v}>{label(v)}</option>)}
              </select>
            </label>
          );
        })}
      </div>
      {Object.keys(filters).length > 0 && (
        <div className="mt-4 flex flex-wrap items-center gap-2 text-xs">
          {Object.entries(filters).flatMap(([key, values]) => values.map(value => (
            <ArchiveLink key={key + value} scroll={false} className="rounded-lg border bg-card px-3 py-2 text-foreground hover:border-link"
              href={archivePath({ ...filters, [key]: values.filter(v => v !== value) })}
              aria-label={`Remove ${key} filter ${value}`}>
              {key === "q" ? `“${value}”` : label(value)} <span className="ml-1 text-link">×</span>
            </ArchiveLink>
          )))}
          <ArchiveLink href="/decisions" scroll={false} className="px-2 font-semibold hover:underline">Clear all</ArchiveLink>
        </div>
      )}
    </form>
  );
}
