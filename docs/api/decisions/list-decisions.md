# GET /decisions

Browse the archive without generating an answer. Each FIA document appears once, including documents that list several drivers.

| Property | Value |
| --- | --- |
| Last updated | 2026-12-12 |
| Access | Public, read-only, no OpenAI calls |
| Method and path | `GET /decisions` |

## Query parameters

All filters are optional. Combine fields to narrow the results. For driver, event and offence, repeat the parameter to match any of up to 50 values per field. Each text parameter takes 1–120 characters. Use the exact values from `choices`.

| Name | Meaning |
| --- | --- |
| `driver` | Full name, including drivers in multi-driver tables |
| `team` | Competitor or the sole addressee of a letter. Tables addressed to everyone have no team. |
| `event` | Full event name, including “Grand Prix” |
| `session` | Session as published, such as `Race` |
| `offence` | Extracted offence category, such as `causing_collision` |
| `penalty` | Extracted penalty type. Use `none` for no penalty and `unknown` for missing labels. |
| `q` | English full-text search across the indexed decision fields, including title and reasons |
| `page` | 1–100000, default 1 |
| `limit` | 1–50 documents per page, default 20 |

```sh
curl 'http://127.0.0.1:8000/decisions?session=Race&offence=causing_collision&limit=1'
```

## Success response — 200 OK

| Field | Type | Meaning |
| --- | --- | --- |
| `total` | integer | Matching documents before pagination |
| `page`, `limit` | integers | Requested page and size |
| `choices` | object | Archive-wide arrays of possible values for each of the six filters |
| `decisions` | array | Summaries ordered by date descending, event, document number descending and ref |

The example returns 25 matches in the December 2026 archive. Its first summary is shown below.

```json
{
  "ref": "2026/Abu Dhabi Grand Prix/49",
  "title": "Infringement - Car 10 - Causing a collision with Car 41",
  "date": "2026-12-06", "event": "Abu Dhabi Grand Prix", "doc_number": 49,
  "session": "Race", "driver": "Pierre Gasly", "drivers": ["Pierre Gasly"],
  "team": "BWT Alpine F1 Team", "offence_type": "causing_collision",
  "penalty_type": "time_penalty", "penalty_value": "5 s", "outcome": "penalty",
  "has_replay": true
}
```

The date, session, individual driver, team, offence, penalty type, penalty value and outcome can be null.
An empty page has `decisions: []`. Unknown filter values give zero matches. Invalid lengths and pagination
return [422 validation errors](../README.md#shared-errors).

## Workflow and evidence

Pass the arrays in [an answer’s matching filters](../ask/ask-question.md) as repeated parameters.
The [SQL queries](../../../backend/src/undercut/decisions/explorer.py) use the same predicates as the report.
Add `penalty` to open a single breakdown count. Reset the page to 1 after changing filters.
Open a [decision](get-decision.md) by its ref. See the [route](../../../backend/src/undercut/server/routes/decisions.py)
and [tests](../../../backend/tests/test_explorer.py).

## Changelog

| Date | Change |
| --- | --- |
| 2026-12-12 | Added paginated browsing, search and filters. |
