#!/usr/bin/env node
/**
 * Zero-dependency MIT-licensed MCP stdio server for:
 * Hotpads Rental Scraper on RapidAPI.
 *
 * Listing: https://rapidapi.com/benthepythondev0/api/hotpads-rental-scraper
 * Endpoint: POST https://hotpads-rental-scraper.p.rapidapi.com/
 */

import readline from "node:readline";
import { fileURLToPath } from "node:url";

export const SERVER_NAME = "hotpads-rental-scraper-mcp";
export const SERVER_VERSION = "1.0.0";
export const PROTOCOL_VERSION = "2025-06-18";
export const RAPIDAPI_HOST = "hotpads-rental-scraper.p.rapidapi.com";
export const RAPIDAPI_ENDPOINT = `https://${RAPIDAPI_HOST}/`;
export const LISTING_URL = "https://rapidapi.com/benthepythondev0/api/hotpads-rental-scraper";

export const VALID_PROPERTY_TYPES = [
  "apartments-for-rent",
  "houses-for-rent",
  "condos-for-rent",
  "townhomes-for-rent",
  "rooms-for-rent",
];
export const VALID_PET_POLICIES = ["", "dogs", "cats", "dogs,cats"];
export const VALID_SORT_ORDERS = ["best_match", "newest", "price_low_to_high", "price_high_to_low"];
export const MAX_LISTINGS = 20;
export const DEFAULT_MAX_LISTINGS = 10;
export const DEFAULT_LOCATION = "austin-tx";
export const DEFAULT_PROPERTY_TYPE = "apartments-for-rent";

const TOOL_ANNOTATIONS = {
  readOnlyHint: true,
  destructiveHint: false,
  idempotentHint: true,
  openWorldHint: true,
};

export const TOOLS = [
  {
    name: "search_hotpads_rentals",
    description:
      "Search US rental listings on HotPads by city slug, city name, or ZIP code without a browser or login. Returns up to 20 listings per request with 39 fields including price_min, price_max, beds_min, baths_min, sqft_min, address, coordinates, listed_at, available_date, is_verified, has_3d_tour, has_special_offer, units_available, phone, amenities, and lead_score. Set includeDetails=true for pet_policy with fees and nearby schools.",
    annotations: TOOL_ANNOTATIONS,
    inputSchema: {
      type: "object",
      properties: {
        location: {
          type: "string",
          default: DEFAULT_LOCATION,
          description: "US city-state slug (e.g. 'austin-tx', 'san-francisco-ca'), city name ('Austin, Texas'), or ZIP code ('78758').",
        },
        propertyType: {
          type: "string",
          enum: VALID_PROPERTY_TYPES,
          default: DEFAULT_PROPERTY_TYPE,
          description: "Rental property type: apartments-for-rent, houses-for-rent, condos-for-rent, townhomes-for-rent, or rooms-for-rent.",
        },
        minPrice: { type: "integer", minimum: 0, maximum: 1000000 },
        maxPrice: { type: "integer", minimum: 0, maximum: 1000000 },
        minBeds: { type: "integer", minimum: 0, maximum: 4, description: "Minimum bedrooms: 0 (any), 1-3, or 4 (4+)." },
        maxBeds: { type: "integer", minimum: 0, maximum: 3, description: "Maximum bedrooms: 0 (studios only) or 1-3." },
        petsAllowed: { type: "string", enum: VALID_PET_POLICIES, default: "", description: "Filter for dogs, cats, dogs,cats, or empty for any." },
        sortBy: { type: "string", enum: VALID_SORT_ORDERS, default: "best_match", description: "Sort order: best_match, newest, price_low_to_high, or price_high_to_low." },
        maxListings: {
          type: "integer",
          minimum: 1,
          maximum: MAX_LISTINGS,
          default: DEFAULT_MAX_LISTINGS,
          description: "Maximum listings to return per request (1 to 20 on RapidAPI).",
        },
        includeDetails: {
          type: "boolean",
          default: false,
          description: "Open each listing page to add pet_policy with fees, nearby schools, available_date, baths, sqft, amenities, description, and phone.",
        },
        includePhotos: { type: "boolean", default: true },
      },
      additionalProperties: false,
    },
  },
  {
    name: "get_hotpads_listing_details",
    description:
      "Fetch full listing detail fields for one or more direct HotPads listing URLs (mode: 'direct_urls'), including bathrooms, square feet, amenities, description, phone, pet_policy, available_date, and nearby schools.",
    annotations: TOOL_ANNOTATIONS,
    inputSchema: {
      type: "object",
      required: ["listingUrls"],
      properties: {
        listingUrls: {
          type: "array",
          items: { type: "string" },
          minItems: 1,
          maxItems: MAX_LISTINGS,
          description: "One or more direct HotPads /pad or /building URLs (up to 20 per RapidAPI call).",
        },
        includePhotos: { type: "boolean", default: true },
      },
      additionalProperties: false,
    },
  },
  {
    name: "find_top_hotpads_leads",
    description:
      "Search HotPads rentals in a US city or ZIP and filter/rank leads by lead_score, verification badge, contact phone availability, special offers, and minimum available units.",
    annotations: TOOL_ANNOTATIONS,
    inputSchema: {
      type: "object",
      properties: {
        location: { type: "string", default: DEFAULT_LOCATION },
        propertyType: { type: "string", enum: VALID_PROPERTY_TYPES, default: DEFAULT_PROPERTY_TYPE },
        minPrice: { type: "integer", minimum: 0, maximum: 1000000 },
        maxPrice: { type: "integer", minimum: 0, maximum: 1000000 },
        minBeds: { type: "integer", minimum: 0, maximum: 4 },
        maxBeds: { type: "integer", minimum: 0, maximum: 3 },
        petsAllowed: { type: "string", enum: VALID_PET_POLICIES, default: "" },
        sortBy: { type: "string", enum: VALID_SORT_ORDERS, default: "newest" },
        maxListings: { type: "integer", minimum: 1, maximum: MAX_LISTINGS, default: DEFAULT_MAX_LISTINGS },
        includeDetails: { type: "boolean", default: false },
        minLeadScore: { type: "integer", minimum: 0, maximum: 100, default: 0 },
        verifiedOnly: { type: "boolean", default: false, description: "Keep only listings where is_verified is true." },
        requirePhone: { type: "boolean", default: false, description: "Keep only listings that include a contact phone number." },
        specialOfferOnly: { type: "boolean", default: false, description: "Keep only listings with has_special_offer set to true." },
        minUnitsAvailable: { type: "integer", minimum: 0, default: 0, description: "Keep only listings with at least this many units_available." },
      },
      additionalProperties: false,
    },
  },
  {
    name: "summarize_hotpads_market",
    description:
      "Summarize HotPads rental market stats for a US city or ZIP: min/median/max monthly rent, verified share, phone-contact share, total units available, average lead_score, ZIP code counts, newest listed_at timestamp, and top 5 leads.",
    annotations: TOOL_ANNOTATIONS,
    inputSchema: {
      type: "object",
      properties: {
        location: { type: "string", default: DEFAULT_LOCATION },
        propertyType: { type: "string", enum: VALID_PROPERTY_TYPES, default: DEFAULT_PROPERTY_TYPE },
        minPrice: { type: "integer", minimum: 0, maximum: 1000000 },
        maxPrice: { type: "integer", minimum: 0, maximum: 1000000 },
        minBeds: { type: "integer", minimum: 0, maximum: 4 },
        maxBeds: { type: "integer", minimum: 0, maximum: 3 },
        petsAllowed: { type: "string", enum: VALID_PET_POLICIES, default: "" },
        sortBy: { type: "string", enum: VALID_SORT_ORDERS, default: "newest" },
        maxListings: { type: "integer", minimum: 1, maximum: MAX_LISTINGS, default: DEFAULT_MAX_LISTINGS },
      },
      additionalProperties: false,
    },
  },
];

function clampInt(value, min, max, fallback) {
  if (value === undefined || value === null || value === "") return fallback;
  const n = Math.trunc(Number(value));
  if (!Number.isFinite(n)) return fallback;
  return Math.max(min, Math.min(max, n));
}

export function normalizeLocation(raw) {
  const text = String(raw || "").trim();
  if (!text) return DEFAULT_LOCATION;
  if (/^\d{5}$/.test(text)) return text;
  if (text.includes(",")) return text;
  return text.toLowerCase();
}

export function buildSearchPayload(args = {}) {
  const propertyType = VALID_PROPERTY_TYPES.includes(args.propertyType)
    ? args.propertyType
    : DEFAULT_PROPERTY_TYPE;
  const petsAllowed = VALID_PET_POLICIES.includes(args.petsAllowed) ? args.petsAllowed : "";
  const sortBy = VALID_SORT_ORDERS.includes(args.sortBy) ? args.sortBy : "best_match";

  const payload = {
    mode: "search",
    location: normalizeLocation(args.location),
    propertyType,
    sortBy,
    maxListings: clampInt(args.maxListings, 1, MAX_LISTINGS, DEFAULT_MAX_LISTINGS),
    includeDetails: Boolean(args.includeDetails),
    includePhotos: args.includePhotos === undefined ? true : Boolean(args.includePhotos),
  };

  if (petsAllowed) payload.petsAllowed = petsAllowed;

  const minPrice = clampInt(args.minPrice, 0, 1000000, undefined);
  const maxPrice = clampInt(args.maxPrice, 0, 1000000, undefined);
  const minBeds = clampInt(args.minBeds, 0, 4, undefined);
  const maxBeds = clampInt(args.maxBeds, 0, 3, undefined);

  if (minPrice !== undefined) payload.minPrice = minPrice;
  if (maxPrice !== undefined) payload.maxPrice = maxPrice;
  if (minBeds !== undefined) payload.minBeds = minBeds;
  if (maxBeds !== undefined) payload.maxBeds = maxBeds;

  return payload;
}

export function buildDirectUrlsPayload(args = {}) {
  const raw = Array.isArray(args.listingUrls) ? args.listingUrls : [];
  const urls = [];
  for (const item of raw) {
    const clean = String(item || "").trim();
    if (clean && /^https?:\/\/(www\.)?hotpads\.com\//i.test(clean) && !urls.includes(clean)) {
      urls.push(clean);
    }
  }
  if (!urls.length) {
    throw new Error("listingUrls must contain at least one valid https://hotpads.com/ listing URL.");
  }
  const capped = urls.slice(0, MAX_LISTINGS);
  return {
    mode: "direct_urls",
    listingUrls: capped,
    maxListings: capped.length,
    includePhotos: args.includePhotos === undefined ? true : Boolean(args.includePhotos),
  };
}

export function filterAndRankLeads(listings = [], options = {}) {
  const minLeadScore = clampInt(options.minLeadScore, 0, 100, 0);
  const verifiedOnly = Boolean(options.verifiedOnly);
  const requirePhone = Boolean(options.requirePhone);
  const specialOfferOnly = Boolean(options.specialOfferOnly);
  const minUnitsAvailable = clampInt(options.minUnitsAvailable, 0, 10000, 0);

  return listings
    .filter((row) => {
      if (!row || typeof row !== "object") return false;
      const score = Number(row.lead_score ?? 0);
      if (score < minLeadScore) return false;
      if (verifiedOnly && row.is_verified !== true) return false;
      if (requirePhone && !String(row.phone || "").trim()) return false;
      if (specialOfferOnly && row.has_special_offer !== true) return false;
      if (minUnitsAvailable > 0 && Number(row.units_available ?? 0) < minUnitsAvailable) return false;
      return true;
    })
    .sort((a, b) => {
      const scoreDiff = Number(b.lead_score ?? 0) - Number(a.lead_score ?? 0);
      if (scoreDiff !== 0) return scoreDiff;
      const unitsDiff = Number(b.units_available ?? 0) - Number(a.units_available ?? 0);
      if (unitsDiff !== 0) return unitsDiff;
      return Number(a.price_min ?? Number.MAX_SAFE_INTEGER) - Number(b.price_min ?? Number.MAX_SAFE_INTEGER);
    });
}

function median(values) {
  if (!values.length) return null;
  const sorted = [...values].sort((a, b) => a - b);
  const mid = Math.floor(sorted.length / 2);
  return sorted.length % 2 === 1 ? sorted[mid] : Math.round((sorted[mid - 1] + sorted[mid]) / 2);
}

export function summarizeMarket(listings = [], location = DEFAULT_LOCATION, propertyType = DEFAULT_PROPERTY_TYPE) {
  const valid = listings.filter((r) => r && typeof r === "object");
  const prices = valid.map((r) => Number(r.price_min)).filter((n) => Number.isFinite(n) && n > 0);
  const scores = valid.map((r) => Number(r.lead_score)).filter((n) => Number.isFinite(n));
  const verifiedCount = valid.filter((r) => r.is_verified === true).length;
  const phoneCount = valid.filter((r) => String(r.phone || "").trim().length > 0).length;
  const specialOfferCount = valid.filter((r) => r.has_special_offer === true).length;
  const totalUnitsAvailable = valid.reduce((acc, r) => acc + Math.max(0, Number(r.units_available ?? 0)), 0);

  const zipCounts = {};
  for (const r of valid) {
    const zip = String(r.zipcode || "Unknown").trim() || "Unknown";
    zipCounts[zip] = (zipCounts[zip] || 0) + 1;
  }

  const listedDates = valid
    .map((r) => String(r.listed_at || "").trim())
    .filter(Boolean)
    .sort()
    .reverse();

  const topLeads = filterAndRankLeads(valid, {}).slice(0, 5).map((r) => ({
    listing_id: r.listing_id,
    name: r.name,
    address: r.address,
    zipcode: r.zipcode,
    price_min: r.price_min,
    price_max: r.price_max,
    beds_min: r.beds_min,
    beds_max: r.beds_max,
    units_available: r.units_available,
    is_verified: r.is_verified,
    phone: r.phone,
    listed_at: r.listed_at,
    lead_score: r.lead_score,
    url: r.url,
  }));

  return {
    location,
    property_type: propertyType,
    total_listings: valid.length,
    priced_listings: prices.length,
    min_rent: prices.length ? Math.min(...prices) : null,
    median_rent: median(prices),
    max_rent: prices.length ? Math.max(...prices) : null,
    avg_lead_score: scores.length ? Math.round((scores.reduce((a, b) => a + b, 0) / scores.length) * 10) / 10 : null,
    verified_count: verifiedCount,
    phone_contact_count: phoneCount,
    special_offer_count: specialOfferCount,
    total_units_available: totalUnitsAvailable,
    newest_listed_at: listedDates[0] || null,
    zipcode_counts: zipCounts,
    top_leads: topLeads,
  };
}

export async function callHotpadsApi(payload, options = {}) {
  const apiKey = options.apiKey ?? process.env.RAPIDAPI_KEY;
  if (!apiKey) {
    throw new Error(
      `Missing RAPIDAPI_KEY environment variable. Subscribe to the free BASIC tier (10 requests/month) at ${LISTING_URL}`
    );
  }
  const fetchImpl = options.fetchImpl ?? globalThis.fetch;
  const response = await fetchImpl(RAPIDAPI_ENDPOINT, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      "x-rapidapi-host": RAPIDAPI_HOST,
      "x-rapidapi-key": apiKey,
    },
    body: JSON.stringify(payload),
  });

  const text = await response.text();
  if (!response.ok) {
    throw new Error(`RapidAPI HTTP ${response.status}: ${text.slice(0, 300)}`);
  }

  let data;
  try {
    data = JSON.parse(text);
  } catch {
    throw new Error(`Invalid JSON from RapidAPI: ${text.slice(0, 200)}`);
  }
  return Array.isArray(data) ? data : Array.isArray(data?.items) ? data.items : [data];
}

export async function dispatchTool(name, args = {}, options = {}) {
  const fetcher = options.fetcher ?? ((payload) => callHotpadsApi(payload, options));

  if (name === "search_hotpads_rentals") {
    const payload = buildSearchPayload(args);
    const listings = await fetcher(payload);
    return {
      source: LISTING_URL,
      request: payload,
      count: listings.length,
      listings,
    };
  }

  if (name === "get_hotpads_listing_details") {
    const payload = buildDirectUrlsPayload(args);
    const listings = await fetcher(payload);
    return {
      source: LISTING_URL,
      request: payload,
      count: listings.length,
      listings,
    };
  }

  if (name === "find_top_hotpads_leads") {
    const payload = buildSearchPayload({ sortBy: "newest", ...args });
    const listings = await fetcher(payload);
    const leads = filterAndRankLeads(listings, args);
    return {
      source: LISTING_URL,
      request: payload,
      scanned: listings.length,
      matched: leads.length,
      leads,
    };
  }

  if (name === "summarize_hotpads_market") {
    const payload = buildSearchPayload({ sortBy: "newest", ...args });
    const listings = await fetcher(payload);
    return {
      source: LISTING_URL,
      request: payload,
      summary: summarizeMarket(listings, payload.location, payload.propertyType),
    };
  }

  throw new Error(`Unknown tool: ${name}`);
}

export async function handleJsonRpcMessage(msg, options = {}) {
  if (!msg || typeof msg !== "object" || msg.jsonrpc !== "2.0") {
    return {
      jsonrpc: "2.0",
      id: msg?.id ?? null,
      error: { code: -32600, message: "Invalid JSON-RPC 2.0 request" },
    };
  }

  const { id, method, params } = msg;

  if (method === "notifications/initialized" || method === "notifications/cancelled") {
    return null;
  }

  if (method === "initialize") {
    return {
      jsonrpc: "2.0",
      id,
      result: {
        protocolVersion: PROTOCOL_VERSION,
        capabilities: { tools: { listChanged: false } },
        serverInfo: { name: SERVER_NAME, version: SERVER_VERSION },
      },
    };
  }

  if (method === "ping") {
    return { jsonrpc: "2.0", id, result: {} };
  }

  if (method === "tools/list") {
    return { jsonrpc: "2.0", id, result: { tools: TOOLS } };
  }

  if (method === "tools/call") {
    const toolName = params?.name;
    const toolArgs = params?.arguments ?? {};
    try {
      const data = await dispatchTool(toolName, toolArgs, options);
      return {
        jsonrpc: "2.0",
        id,
        result: {
          content: [{ type: "text", text: JSON.stringify(data, null, 2) }],
          structuredContent: data,
          isError: false,
        },
      };
    } catch (err) {
      return {
        jsonrpc: "2.0",
        id,
        result: {
          content: [{ type: "text", text: String(err?.message || err) }],
          isError: true,
        },
      };
    }
  }

  return {
    jsonrpc: "2.0",
    id: id ?? null,
    error: { code: -32601, message: `Method not found: ${method}` },
  };
}

function startStdioServer() {
  const rl = readline.createInterface({ input: process.stdin, terminal: false });
  rl.on("line", async (line) => {
    const trimmed = line.trim();
    if (!trimmed) return;
    let parsed;
    try {
      parsed = JSON.parse(trimmed);
    } catch {
      process.stdout.write(
        JSON.stringify({
          jsonrpc: "2.0",
          id: null,
          error: { code: -32700, message: "Parse error" },
        }) + "\n"
      );
      return;
    }
    const reply = await handleJsonRpcMessage(parsed);
    if (reply !== null) {
      process.stdout.write(JSON.stringify(reply) + "\n");
    }
  });
}

if (process.argv[1] && fileURLToPath(import.meta.url) === process.argv[1]) {
  startStdioServer();
}
