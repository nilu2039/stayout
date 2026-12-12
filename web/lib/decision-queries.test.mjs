import assert from "node:assert/strict";
import { test } from "node:test";
import { dehydrate, hydrate, QueryClient } from "@tanstack/react-query";
import { api } from "./api.ts";
import { decisionQuery, decisionsQuery } from "./decision-queries.ts";
import { readFilters } from "./decisions.ts";

test("hydrated results reuse the server query and isolate filters and pages", async (t) => {
  const server = new QueryClient();
  const browser = new QueryClient();
  const driver = ["Lando Norris", "Max Verstappen"];
  const get = t.mock.method(api, "get", async (_, { params }) => ({
    data: {
      total: 0, page: Number(params.get("page") ?? 1), limit: 20, decisions: [],
      choices: { driver, team: [], event: [], session: [], offence: [], penalty: [] },
    },
  }));
  await server.fetchQuery(decisionsQuery({ driver }, 1));
  hydrate(browser, dehydrate(server));
  const { filters, page } = readFilters(new URLSearchParams("driver=Lando+Norris&driver=Max+Verstappen"));
  await browser.fetchQuery(decisionsQuery(filters, page));
  assert.equal(get.mock.callCount(), 1);
  assert.deepEqual(get.mock.calls[0].arguments[1].params.getAll("driver"), driver);
  await browser.fetchQuery(decisionsQuery(filters, 2));
  await browser.fetchQuery(decisionsQuery({ ...filters, session: ["Race"] }, 1));
  await browser.fetchQuery(decisionsQuery(filters, 1));
  assert.equal(get.mock.callCount(), 3);
});

test("decision queries keep missing refs separate and validate successful responses", async (t) => {
  const client = new QueryClient();
  t.mock.method(api, "get", async (_, { params }) => {
    if (params.ref.endsWith("/999")) throw { isAxiosError: true, response: { status: 404 } };
    return { data: { ref: params.ref } };
  });
  assert.equal(await client.fetchQuery(decisionQuery("2026/British Grand Prix/999")), null);
  await assert.rejects(client.fetchQuery({ ...decisionQuery("2026/British Grand Prix/71"), retry: false }), { name: "ZodError" });
});
