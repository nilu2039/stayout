# GET /rules

Find entries in the latest archived issue of a section.

| Property | Value |
| --- | --- |
| Last updated | 2026-12-12 |
| Access | Public, no authentication or request body |
| Endpoint | `GET /rules` |

## Query parameters

| Name | Type | Requirement |
| --- | --- | --- |
| section | string | Optional, defaults to B. A–F, ISC, DSG or PG |
| q | string | Optional, up to 120 characters |
| page | integer | Optional, starts at 1 and defaults to 1 |

## Response · 200

| Field | Type | Meaning |
| --- | --- | --- |
| total | integer | Matches before paging |
| entries | array | Up to 25 matches in numeric reference order |
| entries[].ref, entries[].section | strings | Stored citation and section code |
| entries[].title, entries[].part | nullable strings | Heading and enclosing part |
| entries[].preview | string | First 160 characters after whitespace normalization |

```sh
curl -X GET 'http://127.0.0.1:8000/rules?section=B&q=B1.8.5'
```

```json
{
  "total": 1,
  "entries": [
    {
      "ref": "B1.8.5",
      "section": "B",
      "title": "Driving",
      "part": "ARTICLE B1: ORGANISATION OF A COMPETITION",
      "preview": "At no time may an F1 Car be driven unnecessarily slowly, erratically or in a manner which could be deemed potentially dangerous to other drivers or any other pe"
    }
  ]
}
```

## Errors

| Status | Body | Cause and action |
| --- | --- | --- |
| 422 | JSON detail array | Correct invalid or missing parameters |

## Workflow and client notes

The server searches the reference, title, part and wording for a literal, case-insensitive substring. An empty search browses the section. Pages past the end return an empty list. Reset the page when changing filters. Open a result with [article detail](get-rule.md).

[API index](../README.md) · [Routes](../../../backend/src/undercut/server/routes/rules.py) · [Lookups](../../../backend/src/undercut/regulations/rulebook.py) · [Tests](../../../backend/tests/test_rulebook.py)

## Changelog

| Date | Change |
| --- | --- |
| 2026-12-12 | Added the interactive rulebook endpoint. |
