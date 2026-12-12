"use client";

import axios from "axios";
import { useEffect, useRef, useState, type ReactNode } from "react";
import { AnswerCard, ReportTitle } from "@/components/answer-card";
import { AskForm } from "@/components/ask-form";
import { StartLights } from "@/components/start-lights";
import { useAsk } from "@/hooks/use-ask";
import { track } from "@/lib/analytics";
import { errorMessage } from "@/lib/api";
import { questionSchema } from "@/lib/schemas";

/** The question box and what it returns: a status line while waiting, then the answer or an error.
 * A shared link (`/s/<id>`, or an older `/?q=`) asks its question on load; every question asked goes into the address
 * bar, as `/?q=` while waiting and as `/s/<id>` once answered.
 * The form stays mounted while editing a report so a draft survives closing the editor. */
export function AskPanel({ initialQuestion, intro, aside, home }: {
  initialQuestion?: string;
  intro?: ReactNode;
  aside?: ReactNode;
  home?: ReactNode;
}) {
  const ask = useAsk();
  const [editing, setEditing] = useState(false);
  const asked = useRef(false);

  // Typed and shared-link questions both go through here, so both are counted with their outcome.
  function run(q: string, source: "form" | "shared_link") {
    track("question_submitted", { source, question: q, question_length: q.length });
    ask.mutate(q, {
      onSuccess: (data) => {
        // the short link replaces the long `?q=` one as soon as the API has stored the question
        if (data.id) window.history.replaceState(null, "", `/s/${data.id}`);
        track("answer_received", { source, cached: data.cached, cited_decisions: data.cited_decisions.length });
      },
      onError: (error) => track("answer_failed", { source, status: axios.isAxiosError(error) ? error.response?.status ?? null : null }),
    });
  }

  function onAsk(q: string) {
    setEditing(false);
    window.scrollTo(0, 0);
    window.history.replaceState(null, "", `/?q=${encodeURIComponent(q)}`);
    run(q, "form");
  }

  const landing = ask.isIdle && !questionSchema.safeParse(initialQuestion).success;

  useEffect(() => {
    const q = questionSchema.safeParse(initialQuestion);
    if (asked.current || !q.success) return; // the ref stops Strict Mode's second run asking twice
    asked.current = true;
    run(q.data, "shared_link");
    // eslint-disable-next-line react-hooks/exhaustive-deps -- once per page load (the ref); `run` is new every render
  }, [initialQuestion, ask]);

  return (
    <div
      data-report={landing ? undefined : ""}
      data-landing={landing ? "" : undefined}
      className="mt-10 lg:data-landing:mt-14 lg:data-landing:grid lg:data-landing:grid-cols-2 lg:data-landing:items-center lg:data-landing:gap-x-12"
    >
      {!landing && (
        <div className="flex flex-wrap items-center justify-between gap-3">
          <p className="race-label flex">{ask.data ? "Stewards’ verdict" : "Stewards’ review"}</p>
          {ask.data && (
            <button className="edit-question" aria-expanded={editing} aria-controls="question-editor" onClick={() => setEditing(!editing)}>
              <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" aria-hidden>
                <path d="M15 5l4 4M4 16 17 3a2.83 2.83 0 0 1 4 4L8 20l-5 1Z"/>
              </svg>
              {editing ? "Close editor" : "Edit question"}
            </button>
          )}
        </div>
      )}
      <div id="question-editor" hidden={!landing && !editing && !ask.isError}>
        {landing && intro}
        <AskForm initialQuestion={initialQuestion} pending={ask.isPending} onAsk={onAsk} />
      </div>
      {landing && <div className="mt-10 lg:mt-0">{aside}</div>}
      {landing && <div className="min-w-0 lg:col-span-2">{home}</div>}
      {!landing && !ask.data && !ask.isError && (
        <>
          <ReportTitle question={ask.variables ?? initialQuestion ?? ""} />
          <StartLights />
        </>
      )}
      {ask.isError && (
        <p className="mt-8 rounded-xl border border-destructive/40 bg-card px-4 py-3 text-sm text-destructive" role="alert">
          {errorMessage(ask.error)}
        </p>
      )}
      {ask.data && <AnswerCard data={ask.data} />}
    </div>
  );
}
