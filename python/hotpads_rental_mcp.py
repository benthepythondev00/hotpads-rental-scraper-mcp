#!/usr/bin/env python3
"""Zero-dependency MIT-licensed Python MCP stdio server for Hotpads Rental Scraper on RapidAPI.

Listing: https://rapidapi.com/benthepythondev0/api/hotpads-rental-scraper
Endpoint: POST https://hotpads-rental-scraper.p.rapidapi.com/
"""
from __future__ import annotations

import json
import os
import re
import statistics
import sys
import urllib.error
import urllib.request
from typing import Any, Callable

SERVER_NAME = "hotpads-rental-scraper-mcp"
SERVER_VERSION = "1.0.0"
PROTOCOL_VERSION = "2025-06-18"
RAPIDAPI_HOST = "hotpads-rental-scraper.p.rapidapi.com"
RAPIDAPI_ENDPOINT = f"https://{RAPIDAPI_HOST}/"
LISTING_URL = "https://rapidapi.com/benthepythondev0/api/hotpads-rental-scraper"

VALID_PROPERTY_TYPES = (
    "apartments-for-rent",
    "houses-for-rent",
    "condos-for-rent",
    "townhomes-for-rent",
    "rooms-for-rent",
)
VALID_PET_POLICIES = ("", "dogs", "cats", "dogs,cats")
VALID_SORT_ORDERS = ("best_match", "newest", "price_low_to_high", "price_high_to_low")
MAX_LISTINGS = 20
DEFAULT_MAX_LISTINGS = 10
DEFAULT_LOCATION = "austin-tx"
DEFAULT_PROPERTY_TYPE = "apartments-for-rent"

TOOL_ANNOTATIONS = {
    "readOnlyHint": True,
    "destructiveHint": False,
    "idempotentHint": True,
    "openWorldHint": True,
}

TOOLS: list[dict[str, Any]] = [
    {
        "name": "search_hotpads_rentals",
        "description": (
            "Search US rental listings on HotPads by city slug, city name, or ZIP code without a browser or login. "
            "Returns up to 20 listings per request with 39 fields including price_min, price_max, beds_min, baths_min, "
            "sqft_min, address, coordinates, listed_at, available_date, is_verified, has_3d_tour, has_special_offer, "
            "units_available, phone, amenities, and lead_score."
        ),
        "annotations": TOOL_ANNOTATIONS,
        "inputSchema": {
            "type": "object",
            "properties": {
                "location": {"type": "string", "default": DEFAULT_LOCATION},
                "propertyType": {"type": "string", "enum": list(VALID_PROPERTY_TYPES), "default": DEFAULT_PROPERTY_TYPE},
                "minPrice": {"type": "integer", "minimum": 0, "maximum": 1000000},
                "maxPrice": {"type": "integer", "minimum": 0, "maximum": 1000000},
                "minBeds": {"type": "integer", "minimum": 0, "maximum": 4},
                "maxBeds": {"type": "integer", "minimum": 0, "maximum": 3},
                "petsAllowed": {"type": "string", "enum": list(VALID_PET_POLICIES), "default": ""},
                "sortBy": {"type": "string", "enum": list(VALID_SORT_ORDERS), "default": "best_match"},
                "maxListings": {"type": "integer", "minimum": 1, "maximum": MAX_LISTINGS, "default": DEFAULT_MAX_LISTINGS},
                "includeDetails": {"type": "boolean", "default": False},
                "includePhotos": {"type": "boolean", "default": True},
            },
            "additionalProperties": False,
        },
    },
    {
        "name": "get_hotpads_listing_details",
        "description": (
            "Fetch full listing detail fields for one or more direct HotPads listing URLs (mode: 'direct_urls'), "
            "including bathrooms, square feet, amenities, description, phone, pet_policy, available_date, and schools."
        ),
        "annotations": TOOL_ANNOTATIONS,
        "inputSchema": {
            "type": "object",
            "required": ["listingUrls"],
            "properties": {
                "listingUrls": {"type": "array", "items": {"type": "string"}, "minItems": 1, "maxItems": MAX_LISTINGS},
                "includePhotos": {"type": "boolean", "default": True},
            },
            "additionalProperties": False,
        },
    },
    {
        "name": "find_top_hotpads_leads",
        "description": (
            "Search HotPads rentals in a US city or ZIP and filter/rank leads by lead_score, verification badge, "
            "contact phone availability, special offers, and minimum available units."
        ),
        "annotations": TOOL_ANNOTATIONS,
        "inputSchema": {
            "type": "object",
            "properties": {
                "location": {"type": "string", "default": DEFAULT_LOCATION},
                "propertyType": {"type": "string", "enum": list(VALID_PROPERTY_TYPES), "default": DEFAULT_PROPERTY_TYPE},
                "minPrice": {"type": "integer", "minimum": 0, "maximum": 1000000},
                "maxPrice": {"type": "integer", "minimum": 0, "maximum": 1000000},
                "minBeds": {"type": "integer", "minimum": 0, "maximum": 4},
                "maxBeds": {"type": "integer", "minimum": 0, "maximum": 3},
                "petsAllowed": {"type": "string", "enum": list(VALID_PET_POLICIES), "default": ""},
                "sortBy": {"type": "string", "enum": list(VALID_SORT_ORDERS), "default": "newest"},
                "maxListings": {"type": "integer", "minimum": 1, "maximum": MAX_LISTINGS, "default": DEFAULT_MAX_LISTINGS},
                "includeDetails": {"type": "boolean", "default": False},
                "minLeadScore": {"type": "integer", "minimum": 0, "maximum": 100, "default": 0},
                "verifiedOnly": {"type": "boolean", "default": False},
                "requirePhone": {"type": "boolean", "default": False},
                "specialOfferOnly": {"type": "boolean", "default": False},
                "minUnitsAvailable": {"type": "integer", "minimum": 0, "default": 0},
            },
            "additionalProperties": False,
        },
    },
    {
        "name": "summarize_hotpads_market",
        "description": (
            "Summarize HotPads rental market stats for a US city or ZIP: min/median/max monthly rent, verified share, "
            "phone-contact share, total units available, average lead_score, ZIP code counts, newest listed_at, and top 5 leads."
        ),
        "annotations": TOOL_ANNOTATIONS,
        "inputSchema": {
            "type": "object",
            "properties": {
                "location": {"type": "string", "default": DEFAULT_LOCATION},
                "propertyType": {"type": "string", "enum": list(VALID_PROPERTY_TYPES), "default": DEFAULT_PROPERTY_TYPE},
                "minPrice": {"type": "integer", "minimum": 0, "maximum": 1000000},
                "maxPrice": {"type": "integer", "minimum": 0, "maximum": 1000000},
                "minBeds": {"type": "integer", "minimum": 0, "maximum": 4},
                "maxBeds": {"type": "integer", "minimum": 0, "maximum": 3},
                "petsAllowed": {"type": "string", "enum": list(VALID_PET_POLICIES), "default": ""},
                "sortBy": {"type": "string", "enum": list(VALID_SORT_ORDERS), "default": "newest"},
                "maxListings": {"type": "integer", "minimum": 1, "maximum": MAX_LISTINGS, "default": DEFAULT_MAX_LISTINGS},
            },
            "additionalProperties": False,
        },
    },
]


def _clamp_int(value: Any, lo: int, hi: int, fallback: int | None) -> int | None:
    if value is None or value == "" or isinstance(value, bool):
        return fallback
    try:
        n = int(value)
    except (TypeError, ValueError):
        return fallback
    return max(lo, min(hi, n))


def normalize_location(raw: Any) -> str:
    text = str(raw or "").strip()
    if not text:
        return DEFAULT_LOCATION
    if re.fullmatch(r"\d{5}", text):
        return text
    if "," in text:
        return text
    return text.lower()


def build_search_payload(args: dict[str, Any] | None = None) -> dict[str, Any]:
    args = args or {}
    prop_type = args.get("propertyType") if args.get("propertyType") in VALID_PROPERTY_TYPES else DEFAULT_PROPERTY_TYPE
    pets = args.get("petsAllowed") if args.get("petsAllowed") in VALID_PET_POLICIES else ""
    sort_by = args.get("sortBy") if args.get("sortBy") in VALID_SORT_ORDERS else "best_match"

    payload: dict[str, Any] = {
        "mode": "search",
        "location": normalize_location(args.get("location")),
        "propertyType": prop_type,
        "sortBy": sort_by,
        "maxListings": _clamp_int(args.get("maxListings"), 1, MAX_LISTINGS, DEFAULT_MAX_LISTINGS),
        "includeDetails": bool(args.get("includeDetails", False)),
        "includePhotos": True if args.get("includePhotos") is None else bool(args.get("includePhotos")),
    }
    if pets:
        payload["petsAllowed"] = pets

    for key, (lo, hi) in (("minPrice", (0, 1000000)), ("maxPrice", (0, 1000000)), ("minBeds", (0, 4)), ("maxBeds", (0, 3))):
        val = _clamp_int(args.get(key), lo, hi, None)
        if val is not None:
            payload[key] = val

    return payload


def build_direct_urls_payload(args: dict[str, Any] | None = None) -> dict[str, Any]:
    args = args or {}
    raw = args.get("listingUrls")
    urls: list[str] = []
    if isinstance(raw, list):
        for item in raw:
            clean = str(item or "").strip()
            if clean and re.match(r"^https?://(www\.)?hotpads\.com/", clean, re.IGNORECASE) and clean not in urls:
                urls.append(clean)
    if not urls:
        raise ValueError("listingUrls must contain at least one valid https://hotpads.com/ listing URL.")
    capped = urls[:MAX_LISTINGS]
    return {
        "mode": "direct_urls",
        "listingUrls": capped,
        "maxListings": len(capped),
        "includePhotos": True if args.get("includePhotos") is None else bool(args.get("includePhotos")),
    }


def filter_and_rank_leads(listings: list[dict[str, Any]], options: dict[str, Any] | None = None) -> list[dict[str, Any]]:
    options = options or {}
    min_score = _clamp_int(options.get("minLeadScore"), 0, 100, 0) or 0
    verified_only = bool(options.get("verifiedOnly", False))
    require_phone = bool(options.get("requirePhone", False))
    special_only = bool(options.get("specialOfferOnly", False))
    min_units = _clamp_int(options.get("minUnitsAvailable"), 0, 10000, 0) or 0

    matched: list[dict[str, Any]] = []
    for row in listings:
        if not isinstance(row, dict):
            continue
        score = float(row.get("lead_score") or 0)
        if score < min_score:
            continue
        if verified_only and row.get("is_verified") is not True:
            continue
        if require_phone and not str(row.get("phone") or "").strip():
            continue
        if special_only and row.get("has_special_offer") is not True:
            continue
        if min_units > 0 and int(row.get("units_available") or 0) < min_units:
            continue
        matched.append(row)

    matched.sort(
        key=lambda r: (
            -float(r.get("lead_score") or 0),
            -int(r.get("units_available") or 0),
            float(r.get("price_min") if r.get("price_min") is not None else 10**12),
        )
    )
    return matched


def summarize_market(
    listings: list[dict[str, Any]],
    location: str = DEFAULT_LOCATION,
    property_type: str = DEFAULT_PROPERTY_TYPE,
) -> dict[str, Any]:
    valid = [r for r in listings if isinstance(r, dict)]
    prices = [int(r["price_min"]) for r in valid if isinstance(r.get("price_min"), (int, float)) and r["price_min"] > 0]
    scores = [float(r["lead_score"]) for r in valid if isinstance(r.get("lead_score"), (int, float))]
    verified_count = sum(1 for r in valid if r.get("is_verified") is True)
    phone_count = sum(1 for r in valid if str(r.get("phone") or "").strip())
    special_count = sum(1 for r in valid if r.get("has_special_offer") is True)
    total_units = sum(max(0, int(r.get("units_available") or 0)) for r in valid)

    zip_counts: dict[str, int] = {}
    for r in valid:
        zipcode = str(r.get("zipcode") or "Unknown").strip() or "Unknown"
        zip_counts[zipcode] = zip_counts.get(zipcode, 0) + 1

    listed_dates = sorted([str(r.get("listed_at") or "").strip() for r in valid if str(r.get("listed_at") or "").strip()], reverse=True)

    top_leads = [
        {
            "listing_id": r.get("listing_id"),
            "name": r.get("name"),
            "address": r.get("address"),
            "zipcode": r.get("zipcode"),
            "price_min": r.get("price_min"),
            "price_max": r.get("price_max"),
            "beds_min": r.get("beds_min"),
            "beds_max": r.get("beds_max"),
            "units_available": r.get("units_available"),
            "is_verified": r.get("is_verified"),
            "phone": r.get("phone"),
            "listed_at": r.get("listed_at"),
            "lead_score": r.get("lead_score"),
            "url": r.get("url"),
        }
        for r in filter_and_rank_leads(valid, {})[:5]
    ]

    return {
        "location": location,
        "property_type": property_type,
        "total_listings": len(valid),
        "priced_listings": len(prices),
        "min_rent": min(prices) if prices else None,
        "median_rent": round(statistics.median(prices)) if prices else None,
        "max_rent": max(prices) if prices else None,
        "avg_lead_score": round(sum(scores) / len(scores), 1) if scores else None,
        "verified_count": verified_count,
        "phone_contact_count": phone_count,
        "special_offer_count": special_count,
        "total_units_available": total_units,
        "newest_listed_at": listed_dates[0] if listed_dates else None,
        "zipcode_counts": zip_counts,
        "top_leads": top_leads,
    }


def call_hotpads_api(payload: dict[str, Any], api_key: str | None = None) -> list[dict[str, Any]]:
    key = api_key if api_key is not None else os.environ.get("RAPIDAPI_KEY", "").strip()
    if not key:
        raise RuntimeError(
            f"Missing RAPIDAPI_KEY environment variable. Subscribe to the free BASIC tier (10 requests/month) at {LISTING_URL}"
        )
    req = urllib.request.Request(
        RAPIDAPI_ENDPOINT,
        data=json.dumps(payload).encode("utf-8"),
        method="POST",
        headers={
            "Content-Type": "application/json",
            "x-rapidapi-host": RAPIDAPI_HOST,
            "x-rapidapi-key": key,
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=90) as resp:
            raw = resp.read().decode("utf-8")
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="ignore")
        raise RuntimeError(f"RapidAPI HTTP {exc.code}: {body[:300]}") from exc

    data = json.loads(raw)
    if isinstance(data, list):
        return data
    if isinstance(data, dict) and isinstance(data.get("items"), list):
        return data["items"]
    return [data]


def dispatch_tool(
    name: str,
    args: dict[str, Any] | None = None,
    fetcher: Callable[[dict[str, Any]], list[dict[str, Any]]] | None = None,
) -> dict[str, Any]:
    args = args or {}
    fn = fetcher or call_hotpads_api

    if name == "search_hotpads_rentals":
        payload = build_search_payload(args)
        listings = fn(payload)
        return {
            "source": LISTING_URL,
            "request": payload,
            "count": len(listings),
            "listings": listings,
        }

    if name == "get_hotpads_listing_details":
        payload = build_direct_urls_payload(args)
        listings = fn(payload)
        return {
            "source": LISTING_URL,
            "request": payload,
            "count": len(listings),
            "listings": listings,
        }

    if name == "find_top_hotpads_leads":
        merged = {"sortBy": "newest", **args}
        payload = build_search_payload(merged)
        listings = fn(payload)
        matches = filter_and_rank_leads(listings, args)
        return {
            "source": LISTING_URL,
            "request": payload,
            "scanned": len(listings),
            "matched": len(matches),
            "leads": matches,
        }

    if name == "summarize_hotpads_market":
        merged = {"sortBy": "newest", **args}
        payload = build_search_payload(merged)
        listings = fn(payload)
        return {
            "source": LISTING_URL,
            "request": payload,
            "summary": summarize_market(listings, payload["location"], payload["propertyType"]),
        }

    raise ValueError(f"Unknown tool: {name}")


def handle_jsonrpc_message(
    msg: Any,
    fetcher: Callable[[dict[str, Any]], list[dict[str, Any]]] | None = None,
) -> dict[str, Any] | None:
    if not isinstance(msg, dict) or msg.get("jsonrpc") != "2.0":
        return {
            "jsonrpc": "2.0",
            "id": msg.get("id") if isinstance(msg, dict) else None,
            "error": {"code": -32600, "message": "Invalid JSON-RPC 2.0 request"},
        }

    req_id = msg.get("id")
    method = msg.get("method")
    params = msg.get("params") or {}

    if method in ("notifications/initialized", "notifications/cancelled"):
        return None
    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": PROTOCOL_VERSION,
                "capabilities": {"tools": {"listChanged": False}},
                "serverInfo": {"name": SERVER_NAME, "version": SERVER_VERSION},
            },
        }
    if method == "ping":
        return {"jsonrpc": "2.0", "id": req_id, "result": {}}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}}
    if method == "tools/call":
        try:
            data = dispatch_tool(params.get("name", ""), params.get("arguments") or {}, fetcher=fetcher)
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": json.dumps(data, indent=2)}],
                    "structuredContent": data,
                    "isError": False,
                },
            }
        except Exception as exc:  # noqa: BLE001
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": str(exc)}],
                    "isError": True,
                },
            }

    return {
        "jsonrpc": "2.0",
        "id": req_id,
        "error": {"code": -32601, "message": f"Method not found: {method}"},
    }


def main() -> None:
    for line in sys.stdin:
        trimmed = line.strip()
        if not trimmed:
            continue
        try:
            parsed = json.loads(trimmed)
        except json.JSONDecodeError:
            sys.stdout.write(json.dumps({"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "Parse error"}}) + "\n")
            sys.stdout.flush()
            continue
        reply = handle_jsonrpc_message(parsed)
        if reply is not None:
            sys.stdout.write(json.dumps(reply) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
