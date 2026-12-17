"use client";

import { useRef, useState, type FormEvent } from "react";
import { Button } from "@/components/ui/button";
import { Textarea } from "@/components/ui/textarea";
import { questionSchema } from "@/lib/schemas";

const EXAMPLES = [
  "What penalties were given for driving unnecessarily slowly in 2026?",
  "Were track limits penalties consistent this season?",
  "What did Hadjar get in Las Vegas, and under which article?",
];
// Asked when the box is empty, so the Ask button never looks dead to a visitor who hasn't typed.
const PLACEHOLDER = "What penalty did Albon get at Silverstone?";

export function AskForm({ initialQuestion = "", pending, onAsk }: {
  initialQuestion?: string;
  pending: boolean;
  onAsk: (question: string) => void;
}) {
  const [question, setQuestion] = useState(initialQuestion);
  const field = useRef<HTMLTextAreaElement>(null);
  const parsed = questionSchema.safeParse(question.trim() ? question : PLACEHOLDER);

  function onSubmit(e: FormEvent) {
    e.preventDefault();
    if (!parsed.success || pending) return;
    setQuestion(parsed.data);
    onAsk(parsed.data);
  }

  return (
    <>
      <form
        onSubmit={onSubmit}
        className="question-box mt-7 grid gap-2 rounded-2xl border bg-card/80 p-4 shadow-[0_20px_60px_-20px_rgb(0_0_0/0.8)] backdrop-blur transition focus-within:border-primary/60 focus-within:shadow-[0_0_0_4px_rgb(255_45_45/0.12),0_20px_60px_-20px_rgb(0_0_0/0.8)]"
      >
        <label htmlFor="q" className="flex items-center gap-2 font-mono text-xs tracking-widest text-flag uppercase">
          <span className="h-3 w-1 bg-flag" aria-hidden />
          Ask the stewards
        </label>
        <Textarea
          ref={field}
          id="q"
          value={question}
          maxLength={500}
          placeholder={PLACEHOLDER}
          onChange={(e) => setQuestion(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === "Enter" && (e.metaKey || e.ctrlKey)) onSubmit(e);
          }}
          className="min-h-20 resize-y rounded-none border-0 bg-transparent p-0 text-lg shadow-none placeholder:text-muted-foreground focus-visible:ring-0 md:text-lg dark:bg-transparent"
        />
        <div className="flex items-center justify-between gap-3">
          <span className="font-mono text-xs text-muted-foreground">{question ? question.length + " / 500" : "⌘ / Ctrl + Enter"}</span>
          <Button
            type="submit"
            size="lg"
            disabled={pending || !parsed.success}
            className="h-11 rounded-full px-6 font-display text-lg font-bold tracking-wide uppercase italic shadow-[0_0_24px_-4px_rgb(255_45_45/0.7)] hover:bg-primary hover:brightness-110"
          >
            {pending ? "Reviewing…" : "Ask →"}
          </Button>
        </div>
      </form>

      <div className="topics mt-4 flex flex-wrap items-center gap-2">
        <span className="mr-1 font-mono text-xs tracking-widest text-faint uppercase">Try</span>
        {EXAMPLES.map((q, i) => (
          <Button
            key={q}
            type="button"
            variant="outline"
            disabled={pending}
            title={q}
            onClick={() => { setQuestion(q); field.current?.focus(); }}
            className="h-auto max-w-full shrink rounded-full border-border bg-transparent px-3.5 py-1.5 text-left text-sm font-normal leading-snug whitespace-normal text-muted-foreground hover:border-primary/60 hover:bg-transparent hover:text-foreground dark:bg-transparent dark:hover:bg-transparent"
          >
            {["Slow driving", "Track limits", "Las Vegas"][i]}
          </Button>
        ))}
      </div>
    </>
  );
}
