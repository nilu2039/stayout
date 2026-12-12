"use client";

import { useEffect, useRef, useState } from "react";
import { track } from "@/lib/analytics";
import { buttonVariants } from "@/components/ui/button";

export function CopyLink({ answerUrl }: { answerUrl?: string }) {
  const [status, setStatus] = useState("Copy link");
  const timer = useRef<number | undefined>(undefined);
  useEffect(() => () => window.clearTimeout(timer.current), []);

  async function copy() {
    try {
      await navigator.clipboard.writeText(answerUrl ?? window.location.origin + window.location.pathname);
    } catch {
      show("Copy URL manually");
      return;
    }
    show("Link copied");
    if (answerUrl) track("share_link_copied");
  }

  function show(message: string) {
    window.clearTimeout(timer.current);
    setStatus(message);
    timer.current = window.setTimeout(() => setStatus("Copy link"), answerUrl ? 2000 : 3000);
  }

  return (
    <button type="button" aria-live="polite" onClick={copy}
      className={answerUrl ? buttonVariants({ variant: "outline", size: "sm", className: "cursor-pointer rounded-lg" }) : "edit-question"}>
      <span key={status} className="state-label inline-flex min-w-[12ch] items-center justify-center gap-1.5">
        <svg aria-hidden width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" strokeLinecap="round" strokeLinejoin="round">
          {status === "Link copied"
            ? <path className="copy-check" pathLength="1" strokeWidth="2" d="m2 8 4 4 8-9" />
            : <g strokeWidth="1.4"><rect x="5" y="5" width="9" height="10" rx="2" /><path d="M2 11V3a2 2 0 0 1 2-2h6" /></g>}
        </svg>
        {status}
      </span>
    </button>
  );
}
