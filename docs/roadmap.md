# Undercut roadmap

Created 12 December 2026 · Proposed priorities

**Start with the Decisions Explorer.** Let fans browse FIA rulings without writing a question or waiting for a model. Reuse the decision pages for comparisons, driver profiles and the daily challenge.

**First milestone** — A fan can open a report, browse every decision behind its totals, filter to race sessions, and share a link to one ruling.

Check off each item when it ships. Add an issue or PR link beside it when work starts. Impact and effort are estimates based on the current code and data. Revisit them as usage and feedback grow.

## Phase 1 — Make the data discoverable

### Decisions Explorer · Very high impact · Medium effort

Implemented and verified locally on 12 December 2026. [Archive API](api/decisions/list-decisions.md) · [Decision details](api/decisions/get-decision.md). Public release pending.

- [ ] Browse all decisions and filter by driver, team, event, session, offence and penalty.
- [ ] Open the full list behind an answer's counts, including matches the answer didn't cite.
- [ ] Give each decision a permanent, indexable page with the ruling, reasons, FIA PDF, relevant articles and replay when available.
- [ ] Link each decision to similar incidents.

### Interactive rulebook · High impact · Low to medium effort

- [ ] Make article citations open the original wording, issue, page and a plain-English explanation.
- [ ] Show related decisions and clearly distinguish guidance from binding rules.
- [ ] Let readers browse the rulebook by section and article.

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

- [ ] **Incremental ingestion** — Preserve labels, embeddings and replays for unchanged decisions. Reprocess new and revised documents before scheduling automatic updates.
- [ ] **Streaming answers** — Show progress for uncached questions and verify citations before marking an answer complete.
- [ ] **Answer verification** — Check numerical claims, including “only” and “all” claims about subsets, against database results.
- [ ] **Continuous integration** — Run the backend and frontend [development checks](../README.md#development) on pull requests.
- [ ] **Answer feedback** — Collect helpful and unhelpful ratings and add verified failure cases to the [evaluation set](../backend/evals/golden-set.jsonl).
