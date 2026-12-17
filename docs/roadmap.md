# StayOut roadmap

Created 12 December 2026 · Proposed priorities

**Decisions Explorer and Interactive Rulebook complete.** Fans can browse every decision behind a report’s totals, filter to race sessions and share a link to one ruling.

After each task, update the relevant items here and the applicable agent guide. Check off work once implemented and verified. CI/CD handles release on push. Link an issue or PR when available. Revisit impact and effort estimates as usage and feedback grow.

## Incident replays

- [x] Checked 195 local replays on 12 December 2026. Refreshed Dutch 68 (lap 65, 15:00:30.862 UTC),
  Mexico City 79 and Chinese Sprint 48 using moving positions. Singapore 61 keeps Bortoleto’s
  speed with no map marker because OpenF1 supplied only zeros. The player labels estimates. All 142 backend and 19 web tests passed.
- [x] Verified all four public replay responses against the local API after the 12 December
  data deploy. Production health, Decisions and Rulebook returned 200.

## Appearance

- [x] Silverstone cars leave tapered, fading trails that follow the circuit in both views.
  On 15 December 2026 Chromium verified alignment through rotation and the lap boundary,
  pause, resume and reduced motion. Checked dark desktop and light mobile layouts.
  Production build, lint, TypeScript and all 19 web tests passed. The local landing page and
  Rulebook B1.8.5 returned 200. API health confirmed PostgreSQL and Redis.
- [ ] Check trail alignment in Safari and Firefox.

- [x] Added short transitions for counts, filter menus and labels, replay controls, theme icons,
  loaded results and successful link copies. Decisions and Rulebook share a loading skeleton.
  On 12 December 2026 Chromium passed at 1280px with motion and 320px with reduced motion,
  including a delayed archive query, a simulated report and clipboard failure.
  The production build, lint, TypeScript and all 19 web tests passed.
- [ ] Check these transitions and reduced motion in Safari and Firefox.

- [x] Added light and dark themes on 12 December 2026. The header remembers a manual choice and
  otherwise follows the device. Verified in Chromium at 320, 390 and 1280px on the home page,
  a simulated report, Decisions Explorer, a ruling and Rulebook B1.8.5.
- [x] The entire Silverstone demo follows the theme. Checked both palettes at 375px and 1280px
  in Chromium, including preservation of playback and view state on theme changes.
- [ ] Check the theme switch and narrow header in Safari and Firefox.

- [x] Ask now works with an empty box: it asks the example question shown in the box and fills it in.
  PostHog (5 to 17 December 2026) showed half of desktop home visits ending within 5 seconds and 21 of 33
  never scrolling, while the Ask button stayed disabled until visitors typed. On 17 December Chromium showed
  an enabled button that filled the box, updated the URL and sent `POST /ask`. Lint, TypeScript, all 19 web
  tests and the production build passed. A full answer was not checked because the local API was not running.
- [ ] After a week, compare the share of home visitors who ask a question and review session replays of short visits.
- [x] Session replay records visitors whose blockers stop `posthog-recorder.js` by name: the recorder is bundled
  in `instrumentation-client.ts` (about 79 KB gzipped). On 17 December 2026 a blocker in the user's Chrome showed
  `(blocked:other)` for the downloaded file. With the bundle, Chromium made no recorder request, recording started
  and snapshots were produced. Lint, TypeScript, all 19 web tests and the production build passed.

## Phase 1 — Make the data discoverable

### Decisions Explorer · Very high impact · Medium effort

Completed on 12 December 2026. [Archive API](api/decisions/list-decisions.md) · [Decision details](api/decisions/get-decision.md).

- [x] Search rulings and reasons, then filter by driver, team, event, session, offence and penalty.
- [x] Search within all six dropdowns by typing part of a label, with or without accents. Use arrow keys and Enter to select a match.
- [x] Open the full list behind an answer's counts, including matches the answer didn't cite.
- [x] Give each decision a permanent, indexable page with the ruling, reasons, FIA PDF, relevant articles and replay when available.
- [x] Link each decision to similar incidents.

### Interactive rulebook · High impact · Low to medium effort

Completed on 12 December 2026. [Browse](api/rules/list-rules.md) · [Article detail](api/rules/get-rule.md) · [Explanations](api/rules/explain-rule.md).

- [x] Make article citations open the original wording, issue, page and a plain-English explanation.
- [x] Show related decisions and clearly distinguish guidance from binding rules.
- [x] Let readers browse the rulebook by section and article.
- [x] Open recognized article IDs from any section. Verified ISC 12.4.1 from Sporting, plus partial IDs and keyword fallback.
- [x] Explain section search and offer clickable examples. All 27 examples returned matches in their sections.
- [x] Link each article to its first page in the original FIA PDF. All nine downloads matched the archived files byte for byte.
- [x] Distinguish appendix citations from similarly numbered articles. Whole appendices open
  separately from their numbered excerpts. Rechecked 542 local PDFs, corrected three ISC
  citation lists and verified a second pass found no changes. None explicitly cited Appendix B1.

Verified with the local archive, a live explanation and production-rendered pages for search,
pagination, rules, guidance, parent fallback and missing sources. After restarting the local API and site
on 13 December 2026, health checks passed and both Appendix B1 and B1.8.5 rendered.
B1.8.5 had 36 citing decisions. The rulebook shows the latest
archived wording. ISC appendices remain incomplete and incident-date matching belongs to Phase 3.

### Shareable reports

- [ ] Save the original answer, citations, counts and generation date so sharing preserves the report.
- [ ] Keep existing question links working and offer an explicit option to ask again with updated data.

## Phase 2 — Give fans a reason to return

### You be the steward · Very high impact · Medium effort

- [ ] Curate incidents where the replay and available facts give fans enough context to judge.
- [ ] Hide the verdict until the fan picks a penalty, then reveal the FIA ruling, reasoning and how others voted.
- [ ] Add a daily challenge, streaks and shareable scores.

### Driver profiles · High impact · Low to medium effort

- [ ] Show investigations, penalties, points awarded that season, common offences and no-further-action decisions.
- [ ] Distinguish individual rulings from mentions in multi-driver documents.
- [ ] Add a replay gallery and teammate comparisons.

### Season statistics · High impact · Medium effort

- [ ] Calculate time penalties, team fines, investigations by circuit and collision outcomes directly from the database.
- [ ] Separate suspended fines from amounts payable and link each statistic to its underlying decisions.

### Race weekend reports · High impact · Medium effort

- [ ] Publish a page for each Grand Prix with rulings by session, penalties, notable incidents and replays.

## Phase 3 — Build the historical archive

### Historical seasons · Very high impact · High effort

- [ ] Add 2025, then 2024, with season filters across search, answers and reports.
- [ ] Match each decision to the regulation issue in force on the incident date.
- [ ] Show article revisions and compare enforcement across seasons.

### Side-by-side incident comparison · Very high impact · Medium effort

- [ ] Compare two decisions by offence, session, penalty, points and mitigating circumstances.
- [ ] Explain differences using cited passages from both rulings. Flag when the documents leave the reason unclear.
- [ ] Synchronize replays when both incidents have reliable timing.

### Race weekend updates

- [ ] Schedule ingestion for the 2027 season, flag incomplete runs and display when the data was last updated.

## Unscheduled ideas

- [ ] **Follow-up questions** · Medium impact · Medium effort — Keep the original incident or filters in context for questions like “What about qualifying?”
- [ ] **New decision alerts** · Medium impact · Medium effort — Let fans subscribe to updates for a driver, event or offence.

## Engineering work across phases

- [x] Rename the public project to StayOut across the web app, share previews, API title, CLI help and documentation.
  Verified the built wordmark, OpenAPI title and CLI help on 12 December 2026. All 19 web tests and 139 backend tests passed, along with lint, TypeScript and the production build.
- [x] Replace the arrow with the StayOut racing S with two red checks in the header, share card, favicon and Apple icon. Checked the 16 px rendering, share card, lint and production build.
- [x] Verified public DNS, HTTPS and the www redirect for `stayout.fyi` on 12 December 2026. The deployed share image and browser API URLs use the new domains. API health and CORS passed.
- [x] Rechecked local DNS and ordinary HTTPS for `stayout.fyi` on 12 December 2026. Both passed.
- [ ] Redirect `undercut.nilanjan.xyz` to `stayout.fyi` with a 308.
- [x] Refreshed the [README](../README.md) and local Las Vegas walkthrough. Checked five screenshots, decoded both demo formats and verified archive counts and links.
- [x] Verified Decisions Explorer and Rulebook after the API release. On 12 December 2026, after `./deploy.sh --data`, the public API returned 200 for `/decisions` and `/rules/detail?ref=B5.13.2`.
- [x] Added McLaren's Abu Dhabi Right of Review decision manually on 12 December 2026. Production returned 543 decisions and answered the review question with documents 67 and 62.
- [x] **FIA document discovery** — On 13 December 2026 the 23 event listings exposed 1,668 PDF links, including 20 outside the old directory. The live listing included Abu Dhabi 67. Broader title matching found Belgium 44 and 45. Mexico City 53, Belgium 24 and Monaco 81 were Technical Delegate reports and stay out of ruling counts. The second scan had zero downloads pending.
- [x] **Review petitions** — Verified numbered decisions, reasons and citations from Abu Dhabi 67 and Monaco 98, 99 and 105. The original rulings identify Norris and Gasly. Monaco 104 records a withdrawal. Monaco 105 orders the deposit returned. The citation refresh retained all five Abu Dhabi references and added wrapped ISC citations to Britain 83 and Belgium 13. The second pass was clean.
- [x] **Incremental ingestion** — Added Belgium 44 and 45 and Monaco 93, 98, 99 and 105 locally. Compared all 543 existing rows and their replays before and after ingestion. A repeat wrote zero decisions. A simulated reissue replaced just one row and was rolled back. All 549 decisions have labels and embeddings. The archive retains 195 replays. All 156 backend tests, Ruff and Pyright passed. Hybrid retrieval on 41 questions scored 0.63 document recall@10, 0.89 article recall@10 and 0.63 MRR.
- [ ] Publish the refreshed archive with `./deploy.sh --data` separately from the Git push and verify the six new rulings on the public API.
- [ ] Link overturned penalties to review outcomes in totals. Monaco 99 rescinded the penalties in 73 and 75. All three remain separate historical rulings.
- [ ] **Streaming answers** — Show progress for uncached questions and verify citations before marking an answer complete.
- [ ] **Answer verification** — Check numerical claims, including “only” and “all” claims about subsets, against database results.
- [ ] **Continuous integration** — Run the backend and frontend [development checks](../README.md#development) on pull requests.
- [ ] **Answer feedback** — Collect helpful and unhelpful ratings and add verified failure cases to the [evaluation set](../backend/evals/golden-set.jsonl).
