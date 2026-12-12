import assert from "node:assert/strict";
import { test } from "node:test";
import { rulePath, ruleSource, searchReference, sectionPath } from "./rulebook.ts";
import { ruleDetailSchema, explanationSchema } from "./schemas.ts";

test("citation and section links round-trip spaces, parentheses and search punctuation", () => {
  const params = path => new URL(path, "https://example.org").searchParams;
  for (const ref of ["ISC 12.4.1e", "B1.6.3(a)", "DSG.NOTES A-C"]) {
    assert.equal(params(rulePath(ref)).get("ref"), ref);
  }
  assert.deepEqual(Object.fromEntries(params(sectionPath("B", "SC & VSC", 2))),
    { section: "B", q: "SC & VSC", page: "2" });
  assert.equal(sectionPath("PG"), "/rulebook?section=PG");
});

test("only known types can be labelled as rules or guidance", () => {
  const source = { ref: "PG.42", doc_type: "guideline", section: "PG", part: null, title: null,
    text: "Offence", issue: 1, pages: [5], issue_date: null, decisions: [] };
  assert.deepEqual(ruleDetailSchema.parse(source), source);
  assert.equal(ruleDetailSchema.safeParse({ ...source, doc_type: "unknown" }).success, false);
  assert.equal(explanationSchema.safeParse({ explanation: "" }).success, false);
});

test("source links target the archived issue and first PDF page", () => {
  const sporting = { section: "B", issue: 9, pages: [85, 86] };
  assert.equal(ruleSource(sporting),
    "https://www.fia.com/system/files/documents/fia_2026_f1_regulations_-_section_b_sporting_-_iss_09_-_2026-10-01.pdf#page=85");
  assert.equal(ruleSource({ ...sporting, issue: 10 }), null);
  for (const [section, issue] of Object.entries({ A: 3, B: 9, C: 21, D: 8, E: 7, F: 11, ISC: 20260625, DSG: 1, PG: 1 })) {
    assert.match(ruleSource({ section, issue, pages: null }), /^https:\/\/www\.fia\.com\/.+\.pdf$/);
  }
});

test("article IDs work independently of the selected section", () => {
  for (const [query, ref] of [
    ["ISC 12.4.1", "ISC 12.4.1"], ["  isc12.4.1.e ", "ISC 12.4.1e"],
    ["b 1.6.3(A)", "B1.6.3a"], ["C9.3", "C9.3"], ["App. B1.1", "APPENDIX B1.1"],
    ["pg 42", "PG.42"], ["dsg.a", "DSG.A"], ["DSG.NOTES A-C", "DSG.NOTES A-C"],
  ]) assert.equal(searchReference(query), ref);
  for (const query of ["Safety car", "B1.8.5 driving", "ISC", "F1", "12.4.1", ""])
    assert.equal(searchReference(query), null);
});
