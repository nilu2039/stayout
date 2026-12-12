"use client";

import { useMutation } from "@tanstack/react-query";
import { api, errorMessage } from "@/lib/api";
import { explanationSchema } from "@/lib/schemas";

export function ExplainRule({ article }: { article: string }) {
  const { mutate, isPending, data, error } = useMutation({
    mutationFn: async () => {
      const result = await api.post<unknown>("/rules/explain", null, { params: { ref: article } });
      return explanationSchema.parse(result.data).explanation;
    },
  });
  return (
    <div className="rounded-xl bg-link-tint p-5" aria-live="polite">
      {data ? <>
        <h2 className="mb-2 font-bold">In plain English</h2>
        <p className="leading-relaxed">{data}</p>
        <p className="mt-2 text-xs text-muted-foreground">AI explanation · Check the FIA wording below.</p>
      </> : <>
        <button className="cursor-pointer font-semibold text-link hover:underline disabled:cursor-wait"
          onClick={() => mutate()} disabled={isPending}>
          {isPending ? "Explaining…" : "Explain in plain English →"}
        </button>
        <p className="mt-1 text-xs text-muted-foreground">Uses AI and shares your question limit.</p>
        {error && <p role="alert" className="mt-2 text-sm">{errorMessage(error)}</p>}
      </>}
    </div>
  );
}
