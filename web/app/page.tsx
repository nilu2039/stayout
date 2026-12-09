import type { Metadata } from "next";
import { Home, questionMetadata } from "@/components/home";

/** `?q=` from a shared link (older links; new ones are `/s/<id>`); the first one if repeated. */
async function sharedQuestion(searchParams: PageProps<"/">["searchParams"]): Promise<string | undefined> {
  const q = (await searchParams).q;
  return (Array.isArray(q) ? q[0] : q)?.slice(0, 500);
}

export async function generateMetadata({ searchParams }: PageProps<"/">): Promise<Metadata> {
  return questionMetadata(await sharedQuestion(searchParams));
}

export default function Page({ searchParams }: PageProps<"/">) {
  return <Home question={sharedQuestion(searchParams)} />;
}
