"use client";

import { CopyLink } from "@/components/copy-link";
import { Button } from "@/components/ui/button";
import { track } from "@/lib/analytics";

/** Copy a link that re-asks this question (`/s/<id>`, or `/?q=` when the API stored no id), or post it on X. */
export function ShareBar({ question, id }: { question: string; id: string | null }) {
  const url = `${window.location.origin}${id ? `/s/${id}` : `/?q=${encodeURIComponent(question)}`}`;
  const post = `https://x.com/intent/post?text=${encodeURIComponent(question)}&url=${encodeURIComponent(url)}`;

  return (
    <div className="share-bar flex flex-wrap items-center gap-2 border-t pt-5">
      <span className="mr-auto font-mono text-xs tracking-widest text-faint uppercase">Share this answer</span>
      <CopyLink answerUrl={url} />
      <Button asChild size="sm" className="cursor-pointer rounded-lg bg-button text-sm hover:bg-action-hover">
        <a
          href={post}
          target="_blank"
          rel="noreferrer"
          className="text-white no-underline"
          onClick={() => track("answer_shared_on_x")}
        >
          Post on X
        </a>
      </Button>
    </div>
  );
}
