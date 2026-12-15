<!-- BEGIN:nextjs-agent-rules -->

## This is NOT the Next.js you know

This version has breaking changes — APIs, conventions, and file structure may all differ from your training data. Read the relevant guide in `node_modules/next/dist/docs/` (resolved from this file's directory; in monorepos the `next` package may not be visible from the repo root) before writing any code. Heed deprecation notices.

This block is written and re-added by `next dev` — verify at `node_modules/next/dist/server/lib/generate-agent-files.js`. Removing it from a diff only re-creates the uncommitted change; committing it with your work keeps the tree clean.

<!-- END:nextjs-agent-rules -->

<!-- BEGIN:nextjs-agent-upgrade -->

## Next.js upgrade reminders

Upgrade reminders emitted by this project's installed Next.js CLI during `next dev` or `next build` are part of the `experimental.agentUpgrade` workflow. Follow these reminders' instructions while respecting user instructions declining upgrades.

<!-- END:nextjs-agent-upgrade -->

## StayOut branding

Keep StayOut as one word with Out in red in the header and share preview.
Keep the SVG paths for the S and both red checks identical in `components/logo-mark.tsx` and `app/icon.svg`.
Regenerate the ICO and Apple icon together. Checked the small icon, rendered share card,
lint and production build on 12 December 2026.
The built header and all 19 web tests passed on 12 December 2026. The README demo now shows both themes,
the replay and B5.13.2 from the local build. See the [roadmap](../docs/roadmap.md) for pending production checks.

## Replays

Show estimated UTC times separately from race control’s original message. A car with no
positions can still have telemetry. Label it as unavailable on the map. Checked TypeScript,
lint and 19 tests on 12 December 2026. The four refreshed replays matched the public API on that date.

## Themes

Keep `next-themes` and Tailwind's dark variant on the same HTML `data-theme` attribute.
The Silverstone card follows the site theme. Keep replay telemetry dark. Verified both card
palettes, pause and top-down state across switches and the T6 link at mobile or desktop sizes. On 12 December 2026,
Chromium passed device changes, keyboard switching, reload and narrow layouts down to 320px.
The production build, lint, TypeScript and 19 tests passed. Safari and Firefox remain unchecked.

## Motion

Keep Silverstone trails on the projected circuit with the same SVG timing as the cars.
Chromium passed rotation, lap rollover and playback checks on 15 December 2026.
See [Appearance](../docs/roadmap.md#appearance) for outstanding browser checks.

Keep loading status text accessible and use the final control state for reduced motion.
On 12 December 2026 Chromium passed at 1280px with motion and 320px with reduced motion.
Checked archive search and loading, Rulebook results, replay controls, theme and copy feedback.
Build, lint, TypeScript and 19 tests passed. Safari and Firefox remain unchecked.

## Decisions Explorer

Keep the six searchable filters in `components/decision-filters.tsx` consistent with the
[archive behavior](../CLAUDE.md) and [roadmap](../docs/roadmap.md). When changing the filters,
check keyboard selection, accent-insensitive search, empty results and preservation of report
filters and keywords. Keep the chevrons square and fixed in size when long labels truncate.

## Interactive Rulebook

Use `lib/rulebook.ts` for links from reports and rulings. Keep issue and page metadata
visible independently of the on-demand explanation. Production responses were checked for
search, pagination, regulation and guidance labels, parent fallback and absent sources.
Continue to label latest issues until historical matching is available.
Check cross-section ID lookup with `ISC 12.4.1` from Sporting (130 decisions on 12 December).
Keep partial IDs and phrases searchable in the current section when no exact source resolves.
Keep three example searches per section in `lib/rulebook.ts`. Check each against `GET /rules`
and verify that an empty result suggests a shorter phrase or another section. All 27 passed.
Keep the original FIA PDF link independent of decision counts. Verify each new issue against
the downloaded file before adding it to `ruleSource`. Checked Appendix B1.1 (page 85), B1.8.5,
PG.42 and ISC 12.4.1e. Link numbered appendix excerpts to the whole
appendix. Verified B1.1 links to B1, including all three excerpts. Keep their citation lists separate.
