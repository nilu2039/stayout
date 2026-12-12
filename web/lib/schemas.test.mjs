import assert from "node:assert/strict";
import { test } from "node:test";
import { askResponseSchema, questionSchema } from "./schemas.ts";

test("question is trimmed and 3 to 500 characters", () => {
  assert.equal(questionSchema.parse("  why?  "), "why?");
  assert.equal(questionSchema.safeParse(" ab ").success, false);
  assert.equal(questionSchema.safeParse("x".repeat(501)).success, false);
});

test("ask response rejects a wrong shape", () => {
  const ok = { question: "q", answer: "a", cited_decisions: [{ ref: "r", title: null, url: null }], cited_articles: [], matching: null, id: "s3HnF5Yz", cached: false };
  assert.deepEqual(askResponseSchema.parse(ok), ok);
  assert.equal(askResponseSchema.safeParse({ ...ok, cited_decisions: [{ ref: "r" }] }).success, false);
  const counted = { ...ok, matching: { filters: {driver: [], event: [], offence: ["unsafe_release"]}, total: 3, in_tables: 1, by_outcome: { penalty: 3 }, by_penalty_type: { fine: 3 } } };
  assert.deepEqual(askResponseSchema.parse(counted), counted);
  assert.equal(askResponseSchema.safeParse({ ...ok, matching: { total: 3 } }).success, false);
});
