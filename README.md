<div align="center">

<img src="web/app/icon.svg" width="64" alt="">

# StayOut

**Was that a penalty?**

Find similar Formula 1 incidents, compare penalties and check the original FIA rulings.

**[Ask a question at stayout.fyi](https://stayout.fyi)** · [Run locally](#run-it-yourself) · [API reference](docs/api/README.md)

[![StayOut demo showing Hadjar’s Las Vegas ruling, replay, Safety Car rule and related decisions](docs/media/intro.gif)](docs/media/intro.mp4)

[Full-resolution video](docs/media/intro.mp4) · [Screenshots](#follow-a-decision) · Local build, 18 seconds

</div>

## Follow a decision

*Why was Hadjar penalised behind the Safety Car in Las Vegas?*

The stewards found that Isack Hadjar slowed more than necessary to create a gap for a pit stop.
They added **10 seconds** to his race time. [Las Vegas decision 64](https://www.fia.com/system/files/decision-document/2026_las_vegas_grand_prix_-_infringement_-_car_6_-_driving_unnecessarily_slowly.pdf)
gives their reasoning and cites Article B5.13.2.

![StayOut’s cited explanation alongside Hadjar and Russell’s positions, speeds and telemetry](docs/media/answer-text.png)

- **Compare penalties.** Try “What penalties were given for driving unnecessarily slowly in 2026?”
  Open the [report totals](docs/media/answer.png) to see the matching decisions, including cases the answer skips.
- **Browse the archive.** In Decisions Explorer, search the stewards’ reasons or filter by driver, team,
  event, session, offence and penalty. Each ruling has a permanent link, the FIA PDF and similar incidents.
- **Check the rule.** Open an article to read its wording, jump to the page in the FIA PDF or request
  a plain-English explanation. The Rulebook labels guidance separately and shows the latest archived
  issue. The wording in force on race day may differ.

| Decisions Explorer | Interactive Rulebook |
| --- | --- |
| [![Three Las Vegas decisions matching Isack Hadjar in light mode](docs/media/decisions.png)](docs/media/decisions.png) | [![Article B5.13.2 in dark mode with its issue, pages and FIA wording](docs/media/rulebook.png)](docs/media/rulebook.png) |

The [home page](docs/media/landing.png) follows your device theme and remembers a manual choice.
Sharing a question saves its text. Opening the link runs the question again, so the answer can change.
Questions go to OpenAI and are recorded for analytics. Leave out personal information.

## 2026 archive

The local archive used for the demo on 12 December 2026 contains **542 decisions across 23 events**.

| Source | Coverage |
| --- | --- |
| FIA | 4,438 excerpts from Sections A–F, the International Sporting Code and two sets of guidelines. ISC appendix coverage is incomplete. |
| OpenF1 | 195 incident replays with positions, speed, gear, throttle and brake |
| Jolpica | Lap-by-lap positions for 23 races |

## How it works

```mermaid
flowchart LR
    subgraph Ingest
        A[fia.com PDFs] -->|scrape| B[Parse<br/>pymupdf spans]
        B --> C[(Postgres)]
        C -->|embed| D[pgvector 384-d]
        C -->|extract<br/>gpt-5.4-mini| E[offence / penalty / outcome]
        F[OpenF1 + Jolpica] -->|fetch-replays / fetch-laps| C
    end
    subgraph Ask
        Q[Question] --> S[Scope<br/>offence, event, driver]
        S --> T[SQL: every matching decision]
        Q --> H[Hybrid search<br/>FTS + vector, RRF]
        T --> L[gpt-5.4<br/>structured answer]
        H --> L
        L --> V[Citation check:<br/>drop refs not in context]
        V --> R[Answer + cited decisions + articles]
    end
```

1. **PDF parsing.** The parser reads positioned text spans. Article IDs are
   bold spans at a fixed x-position, changes since the last issue are pink, deleted wording is pink with a
   strikethrough. Decisions are split into header fields (driver, car, session, time) and body (fact,
   decision, reasons). The Penalty Guidelines table becomes one chunk per offence row. See
   [`docs/parser-choice.md`](docs/parser-choice.md).
2. **Structure from text.** A small model labels each decision with one of 25 offence types, 12 penalty
   types and 4 outcomes (31 of 32 hand labels exact).
3. **Scope, then search.** A question is first mapped to offence types, events and drivers, so
   "all track-limits penalties" pulls *every* matching decision from SQL rather than the 12 most similar.
   Hybrid search (Postgres full-text + pgvector, reciprocal rank fusion) adds the rule text and close cases.
4. **Citation checks.** The model answers with inline `[ref]` citations. Any ref that wasn't in the
   context it was given is dropped and logged, so a citation always points at a real document.
5. **Replays.** Race control's "INCIDENT INVOLVING CARS … NOTED" and "TRACK LIMITS" messages are matched
   to decisions by session, car, time and turn, and the seconds around them are stored for the player.

## Evaluation

Search and answer scores cover the first 40 of the [41 hand-checked questions](backend/evals/golden-set.jsonl).

| What | Score |
|---|---|
| Search (hybrid, k=10): doc recall / article recall / MRR | 0.64 / 0.90 / 0.61 |
| Answers: cited-decision recall / cited-article recall / answer points covered | 0.98 / 0.92 / 0.83 |
| Extraction: hand labels exactly right | 31 / 32 |
| Out-of-scope questions (other seasons, events not loaded) | refused |

A second model splits each answer into claims and checks each one against the documents the answer was
given; the remaining flags are mostly wrong counts ("only", "all") over long tables. Costs: about
2 cents per uncached answer.

## Run it yourself

You need Docker, [uv](https://docs.astral.sh/uv/), Node 20+ and an OpenAI API key.

```bash
cp .env.example .env              # then add OPENAI_API_KEY
docker compose up -d --wait       # Postgres + pgvector, Redis
cd backend
uv sync
uv run alembic upgrade head
```

Place the FIA PDFs in `backend/data/raw/` under `regulations/2026/`, `guidelines/` and `isc/`.
These files are untracked. From `backend/`, load the archive with the commands below.
Embedding and extraction use paid OpenAI calls.

```bash
uv run undercut scrape --season 2026     # stewards' decisions from fia.com (polite: ~1 s between requests)
uv run undercut ingest-regs              # regulations + guidelines + Sporting Code
uv run undercut ingest-decisions         # decisions
uv run undercut embed                    # vectors for both
uv run undercut extract                  # offence / penalty / outcome labels
uv run undercut fetch-laps               # race positions (Jolpica)
uv run undercut fetch-replays            # incident replays (OpenF1; not during a live session)
```

Ask from the terminal, or start the API and the site:

```bash
uv run undercut ask "Were track limits penalties consistent this season?"
uv run undercut serve                    # API on :8000
```

In a second terminal, start the site from the repository root.

```bash
cd web && npm install && npm run dev     # site on :3000
```

<details>
<summary><b>All commands</b></summary>

| Command | What it does |
|---|---|
| `scrape` | Download new and republished FIA decisions. Use `--event Monaco --recheck` to check for silent edits |
| `ingest-regs` | Parse regulation and guideline PDFs into chunks and change records |
| `ingest-decisions` | Load new and revised decisions. Unchanged PDFs retain labels, embeddings and replays |
| `refresh-citations --dry-run` | Preview citation corrections from local PDFs. Omit the flag to apply them while preserving labels, embeddings and replays. |
| `fetch-laps` | Store lap-by-lap race positions from Jolpica |
| `fetch-replays` | Store OpenF1 incident replays for decisions that have none |
| `embed` | Embed chunks and decisions that have no embedding yet |
| `extract` | LLM-extract offence, penalty and outcome for new decisions |
| `ask` | Answer a question with cited refs |
| `eval` | Score search: recall@k and MRR |
| `eval-answers` | Score answers: cited docs/articles, answer points, optional claims check (costs money) |
| `eval-extraction` | Score extraction against hand labels |
| `serve` | Run the FastAPI app |

</details>

## Deploy

The live site runs the API on a VPS and the front end on Vercel.

**API.** It runs on a VPS with Docker: [`compose.prod.yaml`](compose.prod.yaml) starts the API, Postgres and
Redis without publishing any ports. A Caddy reverse proxy, shared with other apps on the server, reaches the
API over an external Docker network called `web` (alias `undercut-api`) and gets its HTTPS certificate
automatically. The server keeps its own `.env` with `POSTGRES_PASSWORD`, `OPENAI_API_KEY`, `CORS_ORIGINS`
(a JSON list holding the site's origin) and optionally `ASK_DAILY_SPEND_CAP_USD` (dollars a day, default 2). [`deploy.sh`](deploy.sh) does the updates:

```bash
./deploy.sh          # code: copy backend/ to the server, rebuild, restart, check /health
./deploy.sh --data   # also replace the server's database with yours and clear cached answers
```

After a race weekend, run the scrape → `fetch-replays` steps above locally, then `./deploy.sh --data`. The
restore runs in one transaction, so the server keeps its old data if it fails. Set `DEPLOY_HOST` (an SSH host,
default `hushmark`) and `API_URL` to deploy somewhere else.

**Front end.** It's a Vercel project with Root Directory `web`. Set these environment variables in Vercel;
both are fixed at build time, so redeploy after changing them:

| Variable | Value |
|---|---|
| `NEXT_PUBLIC_API_URL` | The API's URL, e.g. `https://api.stayout.fyi` |
| `NEXT_PUBLIC_SITE_URL` | The site's own URL, used for link previews, e.g. `https://stayout.fyi` |

Pushes that don't touch `web/` skip the Vercel build ([`web/vercel.json`](web/vercel.json)).

## API

The table covers the local build. The public API did not yet serve the Decisions and Rulebook routes on 12 December 2026.

| Endpoint | |
|---|---|
| `GET /health` | Database and Redis status |
| `GET /decisions` | [Browse and filter rulings](docs/api/decisions/list-decisions.md) without a model call |
| `GET /decisions/detail?ref=` | [Ruling, reasons, FIA PDF, articles and similar incidents](docs/api/decisions/get-decision.md) |
| `GET /rules` | [Browse or search a section](docs/api/rules/list-rules.md) |
| `GET /rules/detail?ref=` | [Article wording, issue and citing decisions](docs/api/rules/get-rule.md) |
| `POST /rules/explain` | [Explain an excerpt](docs/api/rules/explain-rule.md) using the same rate limit and daily budget as `/ask` |
| `GET /questions/{id}` | [Look up a shared question](docs/api/questions/get-shared-question.md) |
| `GET /search?q=&k=&mode=` | Keyword, vector or hybrid search hits |
| `POST /ask` | Cited answer (cached for a day, 30 new questions per IP per hour, daily spend cap) |
| `GET /replay?ref=` | Incident replay for a decision |
| `GET /race-positions?ref=` | Lap-by-lap positions for a race decision |

Full reference with real examples: [`docs/api/`](docs/api/README.md).

## Project layout

```
backend/            Python 3.12 package `undercut` (uv)
  src/undercut/     parsing, decisions, regulations, search, answer, replays, laps, server/
  evals/            golden set and extraction labels
  migrations/       Alembic
web/                Next.js 16, Tailwind v4, shadcn/ui, React Query, zod (design guide: web/DESIGN.md)
docs/               API reference, parser notes, media
docker-compose.yml  Postgres 17 + pgvector, Redis 7
```

## Development

From `backend/`, all of these must pass before a commit:

```bash
uv run ruff check src tests && uv run ruff format src tests
uv run pyright                    # strict mode, 0 errors
uv run pytest -q -p no:warnings
uv run alembic check
```

From `web/`: `npm run lint`, `npx tsc --noEmit`, `npm test`, `npm run build`.

## Data sources and thanks

- Stewards' decisions, regulations and guidelines: published by the FIA at [fia.com](https://www.fia.com).
- Incident positions and car data: [OpenF1](https://openf1.org).
- Race lap positions: [Jolpica](https://github.com/jolpica/jolpica-f1) (Ergast-compatible).

## License

Code: [MIT](LICENSE). The FIA documents and third-party data it reads keep their own terms.

---

<sub>Non-commercial project. Not affiliated with, endorsed by, or connected to Formula 1, the FIA, or
any team. "Formula 1" and "F1" are trademarks of Formula One Licensing B.V. Answers are generated by a
language model and may contain mistakes: check the linked FIA documents.</sub>
