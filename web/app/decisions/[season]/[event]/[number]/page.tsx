import { dehydrate, HydrationBoundary, QueryClient } from "@tanstack/react-query";
import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";
import { cache, Suspense } from "react";
import { CopyDecision } from "@/components/copy-decision";
import { DecisionRuling } from "@/components/decision-ruling";
import { decisionQuery } from "@/lib/decision-queries";
import { decisionPath, decisionRef, incident } from "@/lib/decisions";

type Props = PageProps<"/decisions/[season]/[event]/[number]">;
const load = cache(async (ref: string) => {
  const client = new QueryClient();
  const decision = await client.fetchQuery(decisionQuery(ref));
  if (!decision) notFound();
  return { client, decision };
});

async function getDecision(params: Props["params"]) {
  const ref = decisionRef(await params);
  if (!ref) notFound();
  return load(ref);
}

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const { decision: d } = await getDecision(params);
  return {
    title: `${d.driver ?? d.event} · ${incident(d.title)} · ${d.ref} · Undercut`,
    description: (d.decision ?? d.title).slice(0, 200),
    alternates: { canonical: decisionPath(d.ref) },
  };
}

export default function Page({ params }: Props) {
  return (
    <article className="wrap-anywhere">
      <div className="mb-7 flex items-center justify-between">
        <Link className="text-sm font-semibold hover:underline" href="/decisions">← Decisions Explorer</Link>
        <CopyDecision />
      </div>
      <Suspense fallback={<p role="status" className="font-mono text-sm">Loading ruling…</p>}>
        <Ruling params={params} />
      </Suspense>
    </article>
  );
}

async function Ruling({ params }: Pick<Props, "params">) {
  const { client, decision } = await getDecision(params);
  return (
    <HydrationBoundary state={dehydrate(client)}>
      <DecisionRuling decisionRef={decision.ref} />
    </HydrationBoundary>
  );
}
