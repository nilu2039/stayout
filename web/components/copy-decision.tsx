"use client";

import { useState } from "react";

export function CopyDecision() {
  const [status, setStatus] = useState("Copy link");
  async function copy() {
    try {
      await navigator.clipboard.writeText(window.location.origin + window.location.pathname);
      setStatus("Link copied");
    } catch {
      setStatus("Copy the URL from your address bar");
    }
    setTimeout(() => setStatus("Copy link"), 3000);
  }
  return <button type="button" className="edit-question" aria-live="polite" onClick={copy}>{status}</button>;
}
