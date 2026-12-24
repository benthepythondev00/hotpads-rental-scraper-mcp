import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

import {
  TOOLS,
  buildSearchPayload,
  buildDirectUrlsPayload,
  filterAndRankLeads,
  summarizeMarket,
  handleJsonRpcMessage,
} from "../src/server.mjs";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const sampleListings = JSON.parse(
  fs.readFileSync(path.join(__dirname, "..", "examples", "live-sample-listings.json"), "utf8")
);

test("buildSearchPayload clamps maxListings to 20 and normalizes location", () => {
  const payload = buildSearchPayload({
    location: "Austin-TX",
    propertyType: "apartments-for-rent",
    minPrice: 1400,
    maxPrice: 3200,
    minBeds: 1,
    petsAllowed: "dogs,cats",
    sortBy: "newest",
    maxListings: 99,
    includeDetails: true,
  });
  assert.equal(payload.mode, "search");
  assert.equal(payload.location, "austin-tx");
  assert.equal(payload.maxListings, 20);
  assert.equal(payload.petsAllowed, "dogs,cats");
  assert.equal(payload.sortBy, "newest");
  assert.equal(payload.includeDetails, true);
});

test("buildDirectUrlsPayload validates HotPads URLs and deduplicates", () => {
  const url = "https://hotpads.com/presidium-waterford-austin-tx-78758-25hhzvh/pad";
  const payload = buildDirectUrlsPayload({ listingUrls: [url, url] });
  assert.equal(payload.mode, "direct_urls");
  assert.deepEqual(payload.listingUrls, [url]);
  assert.equal(payload.maxListings, 1);
  assert.throws(() => buildDirectUrlsPayload({ listingUrls: ["https://example.com/nope"] }));
});

test("filterAndRankLeads filters live sample by lead_score, verifiedOnly, and requirePhone", () => {
  const leads = filterAndRankLeads(sampleListings, {
    minLeadScore: 50,
    verifiedOnly: true,
    requirePhone: true,
    minUnitsAvailable: 10,
  });
  assert.equal(leads.length, 2);
  assert.equal(leads[0].lead_score, 60);
  assert.equal(leads[0].units_available, 15);
  assert.equal(leads[1].units_available, 12);
});

test("summarizeMarket computes median rent, verified share, and units from live sample", () => {
  const summary = summarizeMarket(sampleListings, "austin-tx", "apartments-for-rent");
  assert.equal(summary.total_listings, 5);
  assert.equal(summary.priced_listings, 5);
  assert.equal(summary.min_rent, 789);
  assert.equal(summary.median_rent, 1469);
  assert.equal(summary.max_rent, 1695);
  assert.equal(summary.verified_count, 2);
  assert.equal(summary.phone_contact_count, 2);
  assert.equal(summary.total_units_available, 32);
  assert.equal(summary.top_leads.length, 5);
});

test("JSON-RPC initialize, tools/list, and tools/call work offline", async () => {
  const initRes = await handleJsonRpcMessage({ jsonrpc: "2.0", id: 1, method: "initialize" });
  assert.equal(initRes.result.serverInfo.name, "hotpads-rental-scraper-mcp");

  const listRes = await handleJsonRpcMessage({ jsonrpc: "2.0", id: 2, method: "tools/list" });
  assert.equal(listRes.result.tools.length, TOOLS.length);

  const callRes = await handleJsonRpcMessage(
    {
      jsonrpc: "2.0",
      id: 3,
      method: "tools/call",
      params: { name: "summarize_hotpads_market", arguments: { location: "austin-tx" } },
    },
    { fetcher: async () => sampleListings }
  );
  assert.equal(callRes.result.isError, false);
  assert.equal(callRes.result.structuredContent.summary.total_listings, 5);
});
