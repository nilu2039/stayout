"use client";

import { useState } from "react";
import { Button } from "@/components/ui/button";
import { track } from "@/lib/analytics";

/** Copy a link that re-asks this question (`/s/<id>`, or `/?q=` when the API stored no id), or post it on X. */
export function ShareBar({ question, id }: { question: string; id: string | null }) {
  const [copied, setCopied] = useState(false);
  const url = `${window.location.origin}${id ? `/s/${id}` : `/?q=${encodeURIComponent(question)}`}`;
  const post = `https://x.com/intent/post?text=${encodeURIComponent(question)}&url=${encodeURIComponent(url)}`;

  async function copy() {
    await navigator.clipboard.writeText(url);
    track("share_link_copied");
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  }

  return (
    <div className="share-bar flex flex-wrap items-center gap-2 border-t pt-5">
      <span className="mr-auto font-mono text-xs tracking-widest text-faint uppercase">Share this answer</span>
      <Button type="button" variant="outline" size="sm" className="cursor-pointer rounded-lg text-sm" onClick={copy}>
        {copied ? "Link copied" : "Copy link"}
      </Button>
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
