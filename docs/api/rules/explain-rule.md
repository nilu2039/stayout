# POST /rules/explain

Request a short AI explanation of one archived source.

| Property | Value |
| --- | --- |
| Last updated | 2026-12-12 |
| Access | Public, no authentication or request body |
| Endpoint | `POST /rules/explain` |

## Query parameters

| Name | Type | Requirement |
| --- | --- | --- |
| ref | string | Required, 1–80 characters. Use the stored citation from [browse](list-rules.md). |

## Response · 200

| Field | Type | Meaning |
| --- | --- | --- |
| explanation | string | Generated plain English, which may contain errors |

```sh
curl -X POST 'http://127.0.0.1:8000/rules/explain?ref=B1.8.5'
```

```json
{
  "explanation": "An F1 car must not be driven unnecessarily slowly, erratically, or in any way that could be considered dangerous to other drivers or anyone else. The rule does not say what counts as “unnecessarily,” “erratically,” or “potentially dangerous,” so that context is missing here."
}
```

## Errors

| Status | Body | Cause and action |
| --- | --- | --- |
| 422 | JSON detail array | Correct invalid or missing parameters |
| 404 | `{"detail":"article not found"}` | No archived source. Show the missing citation. |
| 429 | JSON detail string | IP bucket empty. Wait before retrying. |
| 503 | JSON detail string | Budget exhausted, Redis budget check failed, missing key, model API error or empty output. Follow the retry message. |

## Workflow and client notes

Resolves the same source as [article detail](get-rule.md). Redis caches by type, source ref, issue and wording for the answer TTL (default 24 hours). A hit bypasses both limits. A miss uses the [shared question limits](../ask/ask-question.md), sends the source excerpt and heading to OpenAI and records spend. No share link is created. Call only on user action. Keep the source readable on failure.

[API index](../README.md) · [Routes](../../../backend/src/undercut/server/routes/rules.py) · [Lookups](../../../backend/src/undercut/regulations/rulebook.py) · [Tests](../../../backend/tests/test_rulebook.py)

## Changelog

| Date | Change |
| --- | --- |
| 2026-12-12 | Added the interactive rulebook endpoint. |
