export function ResultsSkeleton({ message }: { message: string }) {
  return (
    <div role="status" className="mt-9">
      <p className="mb-4 font-mono text-sm leading-9 text-muted-foreground">{message}</p>
      <div aria-hidden className="divide-y divide-line-soft rounded-xl border bg-card">
        {[0, 1, 2].map(row => (
          <div key={row} className="skeleton-row grid gap-3 p-5">
            <div className="h-3 w-24 rounded bg-[var(--line)]" />
            <div className="h-4 w-2/3 rounded bg-[var(--line)]" />
            <div className="h-3 w-5/6 rounded bg-[var(--line)]" />
          </div>
        ))}
      </div>
    </div>
  );
}
