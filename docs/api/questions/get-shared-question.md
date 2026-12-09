# GET /questions/{id}

**In plain words:** The question behind a short share link. Every answered question gets an 8-character
id (returned by [/ask](../ask/ask-question.md) as `id`); the site's link `https://undercut.nilanjan.xyz/s/<id>`
looks the question up here and asks it again, so links stay short instead of carrying the whole question.

| Metadata | Value |
| --- | --- |
| Last updated | 2026-12-09 |
| Availability | All environments; ids exist once `/ask` has answered the question there |

## Endpoint and access

| Property | Value |
| --- | --- |
| Method | `GET` |
| URL | `/questions/{id}` |
| Authentication | None |
| Persistent side effects | None |
| OpenAI calls | None |
| Caching / rate limit | None (one database read) |

## Path parameters

| Name | Type | Required | Rules and meaning |
| --- | --- | --- | --- |
| `id` | string | Yes | Exactly 8 characters from `A–Z a–z 0–9 _ -`: the start of the URL-safe base64 SHA-256 of the question, lower-cased with spacing collapsed. |

```sh
curl 'http://127.0.0.1:8000/questions/FMTtmuV5'
```

## Success response — 200 OK

| Field | Type | Nullable | Meaning |
| --- | --- | --- | --- |
| `id` | string | No | The id asked for. |
| `question` | string | No | The question as first asked (later wordings that differ only in case or spacing share the id and keep this text). |

Real response:

```json
{"id": "FMTtmuV5", "question": "How many penalties did Lewis Hamilton get in 2026?"}
```

## Error responses

| Status | Body | When | Client action |
| --- | --- | --- | --- |
| 404 | `{"detail": "no question with this id"}` | No question stored under this id (mistyped link, or asked on another server). | Show the normal start page. |
| 422 | FastAPI validation list, e.g. `{"detail": [{"type": "string_pattern_mismatch", "loc": ["path", "sid"], ...}]}` | The id is not 8 allowed characters. | Treat like 404. |
| 500 | Plain text `Internal Server Error` | The database is down. | Retry later. |

## Backend workflow

1. `/ask` stores `(id, question)` in the `shared_questions` table after every successful answer, cached or
   not (`shares.save`; insert, ignored when the id exists). If the database write fails, the answer is still
   returned, with `id: null`.
2. This endpoint reads the row by id (`shares.question`).
3. Rows are never deleted. `./deploy.sh --data` leaves the table out of its dump, so replacing the server's
   database after a race keeps every link; the API creates the table at startup if it is missing.

## Client integration notes

- The id is deterministic: the same question (ignoring case and spacing) always has the same id, on any
  server. A client can compute it, but should still take it from `/ask`, which also stores the question.
- Only the question is stored. Opening a link asks it again: the cached answer if one is warm, else a new
  one, which can differ from the answer first shared (newer races, model variation).
- The web page renders `/s/<id>` on the server: it calls this endpoint for the page title and link preview,
  then the browser asks the question as usual.

## Edge cases and limitations

- Two different questions whose ids collide (48 bits) share the first one's row; at this scale that is
  not expected to happen.
- Ids made on a local server do not exist on the live one unless the same question was answered there.

## Related endpoints and evidence

- [/ask](../ask/ask-question.md) returns `id`.
- Implementation: [route](../../../backend/src/undercut/server/routes/questions.py),
  [shares](../../../backend/src/undercut/shares.py), [deploy script](../../../deploy.sh).
- Verification: [API tests](../../../backend/tests/test_api.py) (`test_shared_question`,
  `test_share_id_ignores_case_and_spacing`, `test_ask_without_share_link_when_database_fails`).

## Changelog

| Date | Change |
| --- | --- |
| 2026-12-09 | New endpoint for short share links. |
