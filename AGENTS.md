# StayOut

Use StayOut in public copy. Keep the repository, package and CLI named `undercut`.
The built wordmark, OpenAPI title and CLI help were checked on 12 December 2026.
Verified the racing S at favicon size and in the share card. All 142 backend and 19 web tests passed.
Public DNS and Vercel HTTPS passed for `stayout.fyi` on 12 December 2026.
Local DNS and HTTPS now pass too. The old-domain redirect is pending.
On 12 December 2026 the local replay audit covered 195 rows. Dutch 68 now shows both
cars moving on lap 65. See the [timing rules](docs/api/replay/get-replay.md) and
[roadmap](docs/roadmap.md) for the four refreshed rows verified on the public API.
The README demo and five screenshots were verified against the local build. The public API
returned 200 for Decisions and Rulebook on 12 December 2026.

Read [CLAUDE.md](CLAUDE.md) for shared project guidance and [web/AGENTS.md](web/AGENTS.md)
for Next.js work.

After every task, update [the roadmap](docs/roadmap.md) and the applicable AGENTS.md with
current behavior, verification and remaining work. Keep shared guidance in CLAUDE.md in sync.
Mark implemented and verified items complete. CI/CD handles release on push.

StayOut follows the device theme until the reader selects light or dark. The Silverstone
demo follows both themes. Its fading trails passed Chromium checks in both views on
15 December 2026. The local build and API health check passed that day.
Switching and persistence passed in Chromium on 12 December 2026. See [web guidance](web/AGENTS.md)
for the palette and remaining browser checks.
Chromium also passed the interaction and loading checks with standard and reduced motion
on 12 December 2026. See [Appearance](docs/roadmap.md#appearance) for coverage and pending browsers.

For the [Interactive Rulebook](CLAUDE.md#api-undercutserver-run-with-uv-run-undercut-serve),
keep the source reference, guidance status and shared explanation limits intact. The local
archive and generated explanation were checked on 12 December 2026. After restarting the
API, verify `/health` and `/rulebook?ref=B1.8.5` on the local site. Both passed on
13 December 2026 alongside the full Appendix B1 page. See the roadmap for
remaining ISC coverage and historical issue matching. Shareable reports are next. All nine sections have verified search examples.
Original FIA links were verified for all nine issues. Cross-section article lookup was
verified with ISC 12.4.1 from Sporting. Appendix citations are indexed separately.
Use `uv run undercut refresh-citations --dry-run` from backend before refreshing a season.
The 542-document local refresh preserved labels, embeddings and replays. ISC appendix text remains missing.

On 13 December 2026 the [2026 audit](docs/roadmap.md#engineering-work-across-phases)
found six additional rulings across 23 events. All 549 local decisions have labels and embeddings.
Incremental ingestion preserved the previous 543 rows and 195 replays. The repeat scan and
ingest had no work pending. All 156 backend tests, Ruff and Pyright passed. Keep the append-only manifest and PDF versions together.
See [scraper rules](CLAUDE.md#scraper-rules) for silent revisions. The Git push excludes the local archive. Production data verification
and accounting for overturned penalties in totals remain open.
