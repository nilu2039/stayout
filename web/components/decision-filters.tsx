"use client";

import { useRef, useState, type ComponentProps } from "react";
import { Command } from "cmdk";
import { Popover } from "radix-ui";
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
      Decisions <span className="text-headline">Explorer</span>
    </h1>
  );
}

type FilterName = (typeof filterNames)[number];

function searchable(text: string) {
  return text.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase();
}

function FilterPicker({ name, choices, selected, onChange }: {
  name: FilterName;
  choices: string[];
  selected: string[];
  onChange: (values: string[]) => void;
}) {
  const [open, setOpen] = useState(false);
  const plural = name === "penalty" ? "penalties" : name + "s";
  const current = selected.length > 1 ? `${selected.length} selected` : selected.length ? label(selected[0]) : `All ${plural}`;
  const options = [
    { text: `All ${plural}`, values: [] },
    ...[...new Set([...choices, ...selected])].map(value => ({ text: label(value), values: [value] })),
  ];

  return (
    <div className="min-w-0">
      <label htmlFor={name} className="block pb-1.5 font-mono text-[11px] font-semibold tracking-widest text-muted-foreground uppercase">{name}</label>
      <Popover.Root open={open} onOpenChange={setOpen}>
        <Popover.Trigger id={name} type="button" aria-label={`${name}, ${current}`}
          className={`flex h-11 w-full cursor-pointer items-center justify-between gap-2 rounded-lg border px-3 text-sm font-medium hover:border-link focus-visible:outline-2 focus-visible:outline-link data-[state=open]:border-link ${selected.length ? "border-link bg-link-tint text-link" : "bg-card"}`}>
          <span key={current} className="state-label truncate">{current}</span>
          <svg aria-hidden="true" viewBox="0 0 16 16" fill="none" className={`size-4 shrink-0 motion-safe:transition-transform ${open ? "rotate-180" : ""}`}>
            <path d="m3.5 6 4.5 4.5L12.5 6" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round" />
          </svg>
        </Popover.Trigger>
        <Popover.Portal>
          <Popover.Content align="start" sideOffset={6} collisionPadding={12} aria-label={`Filter by ${name}`}
            className="filter-menu z-50 w-[max(15rem,var(--radix-popover-trigger-width))] max-w-[var(--radix-popover-content-available-width)] overflow-hidden rounded-xl border bg-card shadow-lg">
            <Command label={`Search ${plural}`} loop
              filter={(value, query, keywords) => Number(searchable(keywords?.[0] ?? value).includes(searchable(query.trim())))}>
              <Command.Input placeholder={`Search ${plural}…`}
                className="h-11 w-full border-b px-3 text-base placeholder:text-faint focus-visible:outline-none sm:text-sm" />
              <Command.List className="max-h-[min(17rem,calc(var(--radix-popover-content-available-height)-3rem))] overflow-y-auto overscroll-contain p-1 text-sm">
                <Command.Empty className="px-2 py-3 text-muted-foreground">No matching {plural}</Command.Empty>
                {options.map(({ text, values }) => {
                  const active = values.length ? selected.includes(values[0]) : !selected.length;
                  return (
                    <Command.Item key={values[0] ?? ""} value={values.length ? `option-${values[0]}` : "all"} keywords={[text]}
                      onSelect={() => { setOpen(false); onChange(values); }}
                      className={`flex cursor-pointer items-center justify-between gap-2 rounded-lg px-2 py-2.5 break-words data-[selected=true]:bg-accent ${active ? "font-semibold text-link" : ""}`}>
                      <span className="min-w-0">{text}</span>
                      {active && <span aria-label="Applied">✓</span>}
                    </Command.Item>
                  );
                })}
              </Command.List>
            </Command>
          </Popover.Content>
        </Popover.Portal>
      </Popover.Root>
    </div>
  );
}

export function DecisionFilters({ choices, filters }: { choices: DecisionPage["choices"]; filters: Filters }) {
  const keywords = useRef<HTMLInputElement>(null);

  function apply(next: Filters) {
    const q = keywords.current?.value.trim();
    window.history.pushState(null, "", archivePath({ ...next, q: q ? [q] : [] }));
  }

  return (
    <form role="search" aria-label="Search decisions"
      onSubmit={e => { e.preventDefault(); apply(filters); }}>
      <div className="mb-7 flex flex-wrap items-end justify-between gap-6">
        <ExplorerTitle />
        <div className="flex w-full rounded-xl border bg-card p-1 shadow-xs lg:w-96">
          <input ref={keywords} key={filters.q?.[0] ?? ""} type="search" name="q" defaultValue={filters.q?.[0]} maxLength={120}
            placeholder="Search rulings and reasons" aria-label="Keywords" className="min-w-0 flex-1 rounded-lg px-3 text-sm" />
          <button className="cursor-pointer rounded-lg bg-button px-5 py-2 font-display text-lg font-bold text-white uppercase italic hover:bg-action-hover">Search</button>
        </div>
      </div>
      <div className="grid grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-6">
        {filterNames.map(key => (
          <FilterPicker key={key} name={key} choices={choices[key]} selected={filters[key] ?? []}
            onChange={values => apply({ ...filters, [key]: values })} />
        ))}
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
