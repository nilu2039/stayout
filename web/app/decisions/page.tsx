import { ResultsSkeleton } from "@/components/results-skeleton";
import { dehydrate, HydrationBoundary, QueryClient } from "@tanstack/react-query";
import { Suspense } from "react";
import { DecisionArchive } from "@/components/decision-archive";
import { ExplorerTitle } from "@/components/decision-filters";
import { decisionsQuery } from "@/lib/decision-queries";
import { readFilters } from "@/lib/decisions";

export const metadata = {
  title: "Decisions Explorer · StayOut",
  description: "Browse 2026 Formula 1 stewards’ decisions by driver, team, event, session, offence and penalty.",
};

export default function Page(props: PageProps<"/decisions">) {
  return (
    <>
      <p className="race-label flex">2026 · Stewards’ archive</p>
      <Suspense fallback={
        <>
          <ExplorerTitle />
          <ResultsSkeleton message="Loading decisions…" />
        </>
      }>
        <Archive {...props} />
      </Suspense>
    </>
  );
}

async function Archive({ searchParams }: PageProps<"/decisions">) {
  const { filters, page } = readFilters(await searchParams);
  const client = new QueryClient();
  await client.fetchQuery(decisionsQuery(filters, page));
  return (
    <HydrationBoundary state={dehydrate(client)}>
      <DecisionArchive />
    </HydrationBoundary>
  );
}
