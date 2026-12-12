import assert from "node:assert/strict";
import { test } from "node:test";
import { archivePath, decisionPath, decisionRef, penalty, readFilters } from "./decisions.ts";

test("permanent paths round-trip a ref with encoded spaces or accents", () => {
  const ref = "2026/São Paulo Grand Prix/79";
  const path = decisionPath(ref);
  assert.equal(path, "/decisions/2026/S%C3%A3o%20Paulo%20Grand%20Prix/79");
  const [, , season, event, number] = path.split("/");
  assert.equal(decisionRef({ season, event, number }), ref);
  assert.equal(decisionRef({ season, event: decodeURIComponent(event), number }), ref);
  assert.equal(decisionRef({ season, event: "%2F", number }), null);
  assert.equal(decisionRef({ season, event: "%XY", number }), null);
});

test("report scope keeps all repeated filters on each result page", () => {
  const { filters, page } = readFilters({
    driver: ["Lando Norris", "Liam Lawson"], offence: ["impeding", "track_limits"],
    session: "Race", page: "3", q: "  pit lane ", unrelated: "ignored",
  });
  assert.equal(archivePath(filters, page), "/decisions?driver=Lando+Norris&driver=Liam+Lawson&session=Race&offence=impeding&offence=track_limits&q=pit+lane&page=3");
  assert.equal(archivePath({ ...filters, penalty: ["none"] }).includes("page="), false);
  assert.deepEqual(readFilters({ page: "-2", team: "", q: " " }), { filters: {}, page: 1 });
});

test("no penalty distinguishes no further action from administrative rulings", () => {
  assert.equal(penalty({ penalty_type: "none", outcome: "no_further_action" }), "No further action");
  assert.equal(penalty({ penalty_type: "none", outcome: "administrative" }), "Administrative");
  assert.equal(penalty({ penalty_type: "fine", penalty_value: "€100" }), "€100");
});
