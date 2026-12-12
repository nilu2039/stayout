import type { Metadata } from "next";
import { Suspense } from "react";
import { AskPanel } from "@/components/ask-panel";
import { HowItWorks } from "@/components/how-it-works";
import { SiteShell } from "@/components/site-shell";
import { TrackPanel } from "@/components/track-panel";

/** Title and link preview for a shared question (`/?q=` or `/s/<id>`). */
export function questionMetadata(q: string | undefined): Metadata {
  if (!q) return {};
  const image = `/og?q=${encodeURIComponent(q)}`;
  return {
    title: `${q} · Undercut`,
    openGraph: { title: q, images: [image] },
    twitter: { card: "summary_large_image", title: q, images: [image] },
  };
}

/** Reads the shared question at request time; the heading and footer around it stay prerendered. */
async function SharedAsk({ question }: { question: Promise<string | undefined> }) {
  return <AskPanel initialQuestion={await question} intro={intro} aside={<TrackPanel />} home={<HowItWorks />} />;
}

/** Landing headline and explainer. */
const intro = (
  <>
    <p className="race-label flex">Formula 1 · Stewards’ decisions</p>
    <h1 className="font-display font-extrabold uppercase italic">
      Was that a <span className="block text-primary">penalty?</span>
    </h1>
    <p className="mt-6 max-w-[34rem] text-lg text-muted-foreground">
      Find similar incidents, compare penalties and check the original FIA rulings.
    </p>
  </>
);

/** The whole page; `question` is the shared one to ask on load, if any. */
export function Home({ question }: { question: Promise<string | undefined> }) {
  return (
    <SiteShell>
      <Suspense fallback={<AskPanel intro={intro} aside={<TrackPanel />} home={<HowItWorks />} />}>
        <SharedAsk question={question} />
      </Suspense>
    </SiteShell>
  );
}
