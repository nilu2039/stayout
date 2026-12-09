import type { Metadata } from "next";
import { Home, questionMetadata } from "@/components/home";
import { getSharedQuestion } from "@/lib/api";

/** Short share link: the question stored under the id, asked on load. An unknown id shows the plain landing page. */
async function sharedQuestion(params: PageProps<"/s/[id]">["params"]): Promise<string | undefined> {
  return (await getSharedQuestion((await params).id)) ?? undefined;
}

export async function generateMetadata({ params }: PageProps<"/s/[id]">): Promise<Metadata> {
  return questionMetadata(await sharedQuestion(params));
}

export default function Page({ params }: PageProps<"/s/[id]">) {
  return <Home question={sharedQuestion(params)} />;
}
