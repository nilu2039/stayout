import { TrackCanvas } from "@/components/track-canvas";

// British GP decision 71
const QUESTION = "Was Albon's 10 second penalty for the lap 1 collision at the British GP consistent with other collisions?";

export function TrackPanel() {
  return (
    <section aria-label="Interactive circuit" className="circuit overflow-hidden">
      <TrackCanvas />
      <div id="incident" tabIndex={-1} className="border-t bg-muted p-5 sm:p-6">
        <p className="flex items-center gap-2 font-mono text-xs tracking-widest text-[var(--race-label)] uppercase">
          <span className="h-3 w-1 bg-flag" aria-hidden />
          Race control · Lap 1 · Turn 6
        </p>
        <div className="mt-3 flex flex-wrap items-center justify-between gap-3">
          <div>
            <h3 className="font-display text-2xl font-bold uppercase italic">Albon · 10-second penalty</h3>
            <p className="text-sm text-muted-foreground">Collision between cars 23 and 87</p>
          </div>
          {/* eslint-disable-next-line @next/next/no-html-link-for-pages -- ask via shared link */}
          <a href={`/?q=${encodeURIComponent(QUESTION)}`} className="rounded-lg border border-foreground/40 px-4 py-2 font-display font-bold text-foreground uppercase italic no-underline transition-colors hover:bg-primary hover:text-white">
            Ask about it →
          </a>
        </div>
      </div>
    </section>
  );
}
