import posthog from "posthog-js"
// Bundled so blockers that match the "posthog-recorder.js" file name can't stop session replay (~79 KB gzipped).
import "posthog-js/dist/posthog-recorder"

const token = process.env.NEXT_PUBLIC_POSTHOG_PROJECT_TOKEN?.trim()

// Local runs (dev or a local production build) would mix test traffic into the real numbers.
const isLocal = ["localhost", "127.0.0.1", "[::1]"].includes(window.location.hostname)

if (token) {
  posthog.init(token, {
    // Same-origin path proxied to PostHog (rewrites in next.config.ts), so ad blockers let it through.
    api_host: "/ingest",
    ui_host: "https://us.posthog.com",
    defaults: "2026-08-30",
    capture_exceptions: true,
    debug: process.env.NODE_ENV === "development",
    before_send: isLocal ? () => null : undefined,
  })
} else if (process.env.NODE_ENV === "development") {
  console.error(
    "NEXT_PUBLIC_POSTHOG_PROJECT_TOKEN variable required by PostHog is missing or un-configured, this causes events to be silently missed. This error stops appearing once NEXT_PUBLIC_POSTHOG_PROJECT_TOKEN is configured"
  )
}
