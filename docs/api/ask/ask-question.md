# POST /ask

**In plain words:** Ask a question about 2026 stewards' decisions or regulations and get a short
written answer. Every fact is cited inline with a decision or article ref, and every cited
decision comes with a link to the FIA PDF.

| Metadata | Value |
| --- | --- |
| Last updated | 2026-12-12 |
| Availability | All environments |

## Endpoint and access

| Property | Value |
| --- | --- |
| Method | `POST` |
| URL | `/ask` |
| Authentication | None |
| Persistent side effects | Stores the response in the Redis answer cache for 24 hours; adds its model cost to today's spend total; stores the question with no expiry for its share link ([/questions/{id}](../questions/get-shared-question.md)), cached answers included |
| OpenAI calls | 1 embedding + 2 chat calls per uncached question (scope: `gpt-5.4-mini`; answer: `ANSWER_MODEL`, default `gpt-5.4`, about 2 cents); none when cached |
| Typical latency | 5–15 s uncached (questions across many decisions take longest); milliseconds cached |

## Request body

| Field | Type | Required | Meaning and constraints |
| --- | --- | --- | --- |
| `question` | string | Yes | 3–500 characters. Any wording: names, events, paraphrases ("dawdling behind the safety car"). |

Unknown extra fields are ignored. Send `Content-Type: application/json`.

```sh
curl -X POST http://127.0.0.1:8000/ask \
  -H 'Content-Type: application/json' \
  -d '{"question": "What penalty did Perez get for hitting car 51 in Las Vegas?"}'
```

## Success response — 200 OK

| Field | Type | Nullable | Meaning |
| --- | --- | --- | --- |
| `question` | string | No | The question as sent (for a cached answer: as first asked). |
| `answer` | string | No | The answer, with inline citations in square brackets: `[2026/Las Vegas Grand Prix/61]`, `[B5.13.2]`. |
| `cited_decisions` | array | No | Decisions cited, in citation order; empty if none. |
| `cited_decisions[].ref` | string | No | [Decision ref](../README.md#document-refs). |
| `cited_decisions[].title` | string | Yes | Decision title; null only if the decision vanished between answering and lookup. |
| `cited_decisions[].url` | string | Yes | The FIA PDF on fia.com; null as above. |
| `cited_articles` | string array | No | Regulation, guideline and ISC refs cited, normalised (`B5.13.2(b)` → `B5.13.2b`). |
| `matching` | object | Yes | For a question across decisions (an offence type, a driver's season, "how many"): every 2026 decision in that scope, counted in the database rather than by the model. `null` for one incident or a rule question. |
| `matching.filters` | object | No | Arrays named `driver`, `event` and `offence`. Send each value as a repeated query parameter to [GET /decisions](../decisions/list-decisions.md) to browse every match. |
| `matching.total` | integer | No | Matching decisions. A multi-driver table (deleted lap times, SC2-SC1 times) counts once. |
| `matching.in_tables` | integer | No | How many of them are multi-driver tables. |
| `matching.by_outcome` | object | No | Outcome → count (`penalty`, `no_further_action`, `no_penalty`, `administrative`, or `unknown` if not extracted), most first. |
| `matching.by_penalty_type` | object | No | Penalty type → count (`time_penalty`, `lap_time_deleted`, `none`, …), most first. |
| `id` | string | Yes | Share link id (8 characters): the site's `/s/<id>`, resolved by [/questions/{id}](../questions/get-shared-question.md). The same for any wording that differs only in case or spacing. `null` if the database write failed. |
| `cached` | boolean | No | `true` when served from the answer cache. |

Real response for the example above:

```json
{
  "question": "What penalty did Perez get for hitting car 51 in Las Vegas?",
  "answer": "Perez received a 5-place grid penalty for the next Race in which he participates for causing a collision with Car 51 in Las Vegas, because the original 10-second time penalty could not be served after he retired from the Race [2026/Las Vegas Grand Prix/61].",
  "cited_decisions": [
    {
      "ref": "2026/Las Vegas Grand Prix/61",
      "title": "Infringement - Car 11 - Causing a collision with Car 51",
      "url": "https://www.fia.com/system/files/decision-document/2026_las_vegas_grand_prix_-_infringement_-_car_11_-_causing_a_collision_with_car_51.pdf"
    }
  ],
  "cited_articles": ["ISC App L Ch IV 2d"],
  "matching": null,
  "id": "zCaxneUh",
  "cached": false
}
```

When the documents do not contain the answer (a 2025 race, an event not yet scraped), the answer
says so and cites nothing; this is a 200, not an error.

## Error responses

| HTTP status | Body | When | Client action |
| --- | --- | --- | --- |
| 422 | [Validation error](../README.md#shared-errors), `loc: ["body", "question"]` | `question` missing, shorter than 3 or longer than 500 characters. | Fix the question. |
| 422 | Validation error, `loc: ["body"]` | Missing body, a non-object body, or malformed JSON (`type: "json_invalid"`). | Send `{"question": "…"}` as JSON. |
| 429 | `{"detail": "limit reached: 5 new questions at once, then 30 per hour; try again in a few minutes"}` | This client IP has used its burst of `ASK_BURST` uncached questions and they have not refilled yet (one comes back every 3600 / `ASK_LIMIT_PER_HOUR` seconds, 2 minutes by default). | Wait a few minutes; cached questions still work. |
| 503 | `{"detail": "today's budget for new answers is used up; try again after midnight UTC"}` | Model spend on uncached answers today (all clients together) reached `ASK_DAILY_SPEND_CAP_USD`. | Try again after midnight UTC; cached questions still work. |
| 503 | `{"detail": "new answers are unavailable right now; try again later"}` | Redis is down, so the spend cap can't be checked; or the OpenAI call failed (expired key, outage, quota). | Retry later. |
| 500 | Plain text `Internal Server Error` | OpenAI failed (for example no `OPENAI_API_KEY`), or the database is down. | Retry later. Nothing is cached, but the attempt uses up a rate-limit token and any model calls already made count towards the daily spend. |

## Rate limit, spend cap and caching

Uncached [article explanations](../rules/explain-rule.md) use the same IP bucket and daily budget.

- **Cache first:** the question is lower-cased and its whitespace collapsed, then hashed; a
  cached answer for the same text is returned immediately with `cached: true`. Cached answers
  do not count towards the rate limit or the spend cap. Entries live for `ASK_CACHE_TTL_SECONDS` (24 hours).
- **Then the limit:** a token bucket per client IP. Each uncached question takes a token; a
  client starts with `ASK_BURST` (default 5) and gets them back at `ASK_LIMIT_PER_HOUR` (default 30,
  so one every 2 minutes), never holding more than `ASK_BURST`. So 5 questions at once, then about
  30 an hour. The attempt counts even if answering then fails.
- **Then the spend cap:** the model cost of every uncached answer (tokens from the usage OpenAI
  reports, priced per model; a model with no price is charged at the dearest one) is added to a
  total per UTC day, shared by all clients. Once the total reaches `ASK_DAILY_SPEND_CAP_USD`
  (default $2, about 100 questions on `gpt-5.4`) new questions get 503 until midnight UTC.
  Answers already in progress finish, so the total can pass the cap by a few cents. The query
  embedding (a fraction of a cent) is not counted.
- **Redis down:** the cache and rate limit are skipped (logged), but the spend cap can't be checked,
  so the question is refused with 503 and no model is called.
- **OpenAI fails:** any OpenAI API error (expired key, outage, quota) is logged and returned as
  503 with the same body as Redis down, not a 500 (a 500 carries no CORS headers, so browsers see
  only a network error).

## Backend workflow

1. **Cache, rate limit and spend cap**, as above.
2. **Scope:** a first chat call maps the question to offence categories (24 fixed types such as
   `unsafe_release`, `media_commitments`), drivers and events, when it asks about a kind of offence across
   decisions ("how were unsafe releases punished?"). Event nicknames resolve to stored names
   (Brazil → São Paulo Grand Prix).
   A question about whether one decision was fair ("Was Hamilton's 10 s penalty in Vegas fair?") is
   flagged as an incident: its driver and event are looked up to find that decision's offence type, and the
   scope becomes that offence for every driver all season, so `matching` counts its precedents.
3. **Matching decisions:** for a scoped question, every 2026 decision of those offence types,
   drivers (and events) is counted in SQL (`matching` in the response, and given to the model as
   the totals to use), and up to 60 are loaded with their extracted penalty, points and outcome,
   single-driver decisions first. Drivers match every driver a decision names, including the rows
   of deleted-lap-time and SC2-SC1 tables.
4. **Search:** [hybrid search](../search/search-documents.md) adds the top 12 documents for the
   question (rule text, specific incidents), then the best 3 regulation, guideline or Sporting
   Code chunks ranked below them, so a question naming a driver and event still gets the rules.
5. **Answer:** a second chat call writes the answer from those documents only, citing each fact.
6. **Citation check:** article citations are normalised; citations to anything not given to the
   model are dropped and logged, so every returned ref is a real document that was used.
7. **Links:** titles and FIA URLs are looked up for cited decisions; the response is cached and
   the cost of steps 2 and 5 is added to today's spend.

## Client integration notes

- Render `answer` with its `[ref]` markers as links: decision refs to their
  `cited_decisions[].url`, article refs to [rule detail](../rules/get-rule.md).
- Treat answers as a research aid: they summarise FIA documents but can misread them. Show the
  cited sources next to the answer.
- To refresh a cached answer before it expires, change the question text (or clear the cache
  server-side).

## Edge cases and limitations

- Answers cover the 2026 season only, and only events scraped so far.
- Extracted penalty fields come from an LLM and are about 97% accurate on hand-checked labels;
  borderline cases (for example "formal warning" vs "reprimand") can differ.
- Some answers cite the decisions but not the specific article a question is about.
- The model varies slightly between calls; asking the same uncached question twice can produce
  differently worded answers.

## Related endpoints and evidence

- [Search](../search/search-documents.md) shows the ranked documents behind an answer.
- Implementation: [ask route](../../../backend/src/undercut/server/routes/ask.py),
  [answer pipeline](../../../backend/src/undercut/answer.py), [cache](../../../backend/src/undercut/server/answer_cache.py),
  [rate limit](../../../backend/src/undercut/server/rate_limit.py), [spend cap](../../../backend/src/undercut/server/spend_cap.py), [LLM extraction](../../../backend/src/undercut/decisions/extract.py).
- Verification: [API tests](../../../backend/tests/test_api.py), [answer tests](../../../backend/tests/test_answer.py);
  answer quality is measured by `uv run undercut eval-answers` (40 golden questions; last run
  0.80 of expected points covered).

## Changelog

| Date | Change |
| --- | --- |
| 2026-12-09 | Up to 3 rule chunks are added beyond the top 12 documents; the International Sporting Code (`ISC 14.1.1`, …) can be cited. |
| 2026-12-12 | Linked article sources and documented shared explanation limits. |
| 2026-12-12 | Added `matching.filters` and bumped the cache key to `ask:v3:`. |
| 2026-12-09 | Fairness questions about one decision now match that decision's offence type across drivers (`matching` counts its precedents, not the driver's other decisions at the event). |
| 2026-12-09 | New `id` field (short share links); every answered question is stored for its link. |
| 2026-12-09 | New `matching` field: counts of every decision in the question's scope, from SQL. Driver questions now include multi-driver tables (deleted lap times). Cache key is now `ask:v2:`. |
| 2026-12-09 | OpenAI errors (expired key, outage, quota) return 503 instead of 500. |
| 2026-12-05 | Rate limit is now a token bucket: 5 new questions at once (`ASK_BURST`), refilled at 30 an hour; new 429 message. |
| 2026-12-04 | Evidence links point to `backend/` (folder renamed from `api/`). |
| 2026-12-04 | Daily spend cap (503 when reached); Redis down now refuses new questions instead of answering without limits. |
| 2026-12-04 | Answers now come from `gpt-5.4` (setting `ANSWER_MODEL`); latency and cost updated. |
| 2026-11-30 | Documented ask, its caching and rate limit, the answer pipeline and its limits. |
