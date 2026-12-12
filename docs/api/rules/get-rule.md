# GET /rules/detail

Read the stored FIA text and find rulings citing the article.

| Property | Value |
| --- | --- |
| Last updated | 2026-12-12 |
| Access | Public, no authentication or request body |
| Endpoint | `GET /rules/detail` |

## Query parameters

| Name | Type | Requirement |
| --- | --- | --- |
| ref | string | Required, 1–80 characters. Use the stored citation from [browse](list-rules.md). |

## Response · 200

| Field | Type | Meaning |
| --- | --- | --- |
| ref, section | strings | Resolved source ID and section |
| title, part | nullable strings | Heading and enclosing part |
| doc_type | string | `regulation` or non-binding `guideline` |
| issue, issue_date | integer, nullable ISO date | Archived issue identifier and publication date when known |
| pages | nullable integer array | PDF pages |
| text | string | Extracted wording |
| decisions | array | [Decision summaries](../decisions/list-decisions.md), newest first |

```sh
curl -X GET 'http://127.0.0.1:8000/rules/detail?ref=PG.42'
```

```json
{
  "ref": "PG.42",
  "doc_type": "guideline",
  "issue": 1,
  "pages": [
    5
  ],
  "text": "Offence: Speeding in the pit lane during a race by less than 6km/h\nSporting Regulations article: B1.6.3(a)(iii)\nRace / TTCS: 5s Penalty (penalty points: 0)",
  "section": "PG",
  "title": "Pit Lane Speed limits › Speeding in the pit lane during a race by less than 6km/h",
  "part": "Penalty Guidelines",
  "issue_date": null,
  "decisions": []
}
```

## Errors

| Status | Body | Cause and action |
| --- | --- | --- |
| 422 | JSON detail array | Correct invalid or missing parameters |
| 404 | `{"detail":"article not found"}` | No archived source. Show the missing citation. |

## Workflow and client notes

The latest stored match wins. Parenthesized letters normalize to item IDs. If a lettered item is absent the numbered parent can supply its text. Show the returned reference alongside the requested one. Numbered sources include rulings citing individual letters. This is a citation index, not evidence that the displayed issue was in force on the day. Some ISC appendices are unavailable. Offer [explanation](explain-rule.md) separately.

[API index](../README.md) · [Routes](../../../backend/src/undercut/server/routes/rules.py) · [Lookups](../../../backend/src/undercut/regulations/rulebook.py) · [Tests](../../../backend/tests/test_rulebook.py)

## Appendix references

A request for `APPENDIX B1` joins its three excerpts in numeric order from the latest issue.
`APPENDIX B1.1` is an archive excerpt. The two requests return distinct citation lists.
The same lookup applies to [explanations](explain-rule.md).

## Changelog

| Date | Change |
| --- | --- |
| 2026-12-12 | Whole appendix lookups join excerpts from one issue. |
| 2026-12-12 | Added the interactive rulebook endpoint. |
