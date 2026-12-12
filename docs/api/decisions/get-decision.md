# GET /decisions/detail

Read one FIA ruling, its article references and up to three similar incidents.

| Property | Value |
| --- | --- |
| Last updated | 2026-12-12 |
| Access | Public, read-only, no OpenAI calls |
| Method and path | `GET /decisions/detail` |

| Query parameter | Required | Meaning |
| --- | --- | --- |
| `ref` | Yes | A [decision ref](../README.md#document-refs) of 3–200 characters |

```sh
curl -G http://127.0.0.1:8000/decisions/detail --data-urlencode 'ref=2026/British Grand Prix/71'
```

## Success response — 200 OK

The object includes all [summary fields](list-decisions.md#success-response--200-ok) and the following fields.

| Field | Type | Meaning |
| --- | --- | --- |
| `url` | string | FIA PDF |
| `decision` | string or null | Decision text or the body of an administrative letter |
| `reasons` | string or null | Separate reasons section, when present |
| `penalty_points` | integer or null | Extracted penalty points |
| `articles` | array | Each cited `ref` and a `source` object or null |
| `articles[].source` | object or null | Stored `ref`, `doc_type`, `issue`, `pages` (array or null) and `text`. May be the parent paragraph of a lettered item. |
| `similar` | array | Other decision summaries, excluding this ref |

Selected fields from the example above appear below.

```json
{
  "ref": "2026/British Grand Prix/71",
  "driver": "Alexander Albon",
  "decision": "10 second time penalty.",
  "has_replay": true,
  "articles": [{"ref": "ISC App L Ch IV 2d", "source": null}]
}
```

| Status | Body | Action |
| --- | --- | --- |
| 404 | `{"detail":"decision not found"}` | Check the ref against the archive. |
| 422 | [Validation error](../README.md#shared-errors) | Supply a ref of the required length. |

## Workflow and limitations

The [lookup](../../../backend/src/undercut/decisions/explorer.py) prefers the same specific offence and ranks
by cosine distance using stored embeddings. It can return fewer results when embeddings are missing.
Article text uses the latest stored issue. The issue in force on the incident date may differ.
Some references, including ISC appendices, have no text in the archive. Keep the citation and PDF accessible.
When `has_replay` is true, pass the same ref to [GET /replay](../replay/get-replay.md).

See the [route](../../../backend/src/undercut/server/routes/decisions.py), [schemas](../../../backend/src/undercut/server/schemas.py)
and [tests](../../../backend/tests/test_explorer.py).

## Appendix references

Formula 1 appendix citations retain the `APPENDIX` prefix. For a whole appendix the source
contains its assembled text. ISC Appendix H and L citations can still have null sources.

## Changelog

| Date | Change |
| --- | --- |
| 2026-12-12 | Distinguished appendix citations from article numbers. |
| 2026-12-12 | Added decision details, article lookups and related rulings. |
