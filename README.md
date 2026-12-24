# Hotpads Rental Scraper MCP Wrapper Kit (MIT)

Hotpads Rental Scraper MCP is an open-source, MIT-licensed Model Context Protocol (MCP) stdio server for the [Hotpads Rental Scraper](https://rapidapi.com/benthepythondev0/api/hotpads-rental-scraper) API on RapidAPI. It connects Claude Desktop, Claude Code, Cursor, VS Code, Windsurf, Codex CLI, and OpenAI Agents SDK to live US rental listings on HotPads (39 structured fields per listing, newest-first sorting, direct URL detail enrichment, pet policy, schools, and 0-100 lead scores) without a headless browser, proxy pool, or HotPads login.

- **Runtimes:** Zero-dependency Node.js (`>= 18`, `src/server.mjs`) and Python (`>= 3.10`, `python/hotpads_rental_mcp.py`)
- **API listing:** [Hotpads Rental Scraper on RapidAPI](https://rapidapi.com/benthepythondev0/api/hotpads-rental-scraper)
- **Endpoint:** `POST https://hotpads-rental-scraper.p.rapidapi.com/`
- **Companion templates:** [n8n and Make workflow templates](https://github.com/benthepythondev00/hotpads-rental-scraper-n8n-make-templates)
- **License:** MIT (`LICENSE`)
- **Last verified:** 2026-12-24 (live HTTP 201 response, 5 Austin, TX apartments, 39 fields per listing)

## Why use this instead of building a custom HotPads scraper?

| Requirement | DIY HotPads Scraper | Hotpads Rental Scraper on RapidAPI |
|---|---|---|
| Browser and proxies | Headless browser, residential proxies, React Flight payload maintenance | Single HTTPS `POST` request with `x-rapidapi-key` |
| Structured rental fields | Custom extraction for rent ranges, beds, baths, sqft, and coordinates | 39 flat fields including `price_min`, `price_max`, `beds_min`, `baths_min`, `sqft_min`, `listed_at`, `available_date`, `is_verified`, `units_available`, `phone`, `lead_score` |
| Detail-page enrichment | Separate listing-page crawler for pet fees and school ratings | Built-in `includeDetails: true` or `mode: "direct_urls"` returning `pet_policy` and `schools` |
| New-listing monitoring | Maintain custom sort and timestamp parsing | Built-in `sortBy: "newest"` with ISO `listed_at` timestamps on every row |
| US city and ZIP coverage | Custom slug and boundary resolution | Accepts city slugs (`austin-tx`), city names (`Austin, Texas`), or 5-digit ZIP codes (`78758`) |

This project is an independent open-source wrapper and is not affiliated with HotPads or Zillow.

## What tools does this MCP server provide?

| Tool | Purpose | Key arguments |
|---|---|---|
| `search_hotpads_rentals` | Fetch up to 20 US HotPads listings with all 39 raw fields | `location`, `propertyType`, `minPrice`, `maxPrice`, `minBeds`, `maxBeds`, `petsAllowed`, `sortBy`, `maxListings`, `includeDetails` |
| `get_hotpads_listing_details` | Enrich specific HotPads `/pad` or `/building` URLs in `direct_urls` mode | `listingUrls`, `includePhotos` |
| `find_top_hotpads_leads` | Filter and rank rentals by `lead_score`, `verifiedOnly`, `requirePhone`, `specialOfferOnly`, and `minUnitsAvailable` | `location`, `propertyType`, `minLeadScore`, `verifiedOnly`, `requirePhone`, `specialOfferOnly`, `minUnitsAvailable` |
| `summarize_hotpads_market` | Aggregate min/median/max rent, verified share, phone share, total available units, ZIP counts, newest `listed_at`, and top 5 leads | `location`, `propertyType`, `minPrice`, `maxPrice`, `minBeds`, `maxBeds`, `petsAllowed` |

## Quick start (2 minutes)

1. Subscribe to the free BASIC plan (10 requests per month, up to 200 listings) on [RapidAPI](https://rapidapi.com/benthepythondev0/api/hotpads-rental-scraper) and copy your `x-rapidapi-key`.
2. Clone this repository (no `npm install` or `pip install` needed):

```bash
git clone https://github.com/benthepythondev00/hotpads-rental-scraper-mcp.git
cd hotpads-rental-scraper-mcp
```

3. Run the offline test suite to verify both runtimes:

```bash
node --test tests/test_wrapper.mjs
python3 -m unittest discover -s tests -p "test_*.py" -v
```

4. Add the server to your MCP client using the copy-paste configs below.

## Copy-paste MCP client configs

Ready-to-use config files live in `configs/`.

### Claude Desktop (`configs/claude-desktop.json`)

```json
{
  "mcpServers": {
    "hotpads-rental-scraper": {
      "command": "node",
      "args": ["/ABSOLUTE/PATH/TO/hotpads-rental-scraper-mcp/src/server.mjs"],
      "env": {
        "RAPIDAPI_KEY": "YOUR_RAPIDAPI_KEY"
      }
    }
  }
}
```

### Claude Code (`configs/claude-code.md`)

```bash
claude mcp add hotpads-rental-scraper   -e RAPIDAPI_KEY=YOUR_RAPIDAPI_KEY   -- node "/ABSOLUTE/PATH/TO/hotpads-rental-scraper-mcp/src/server.mjs"
```

### Cursor (`configs/cursor.mcp.json`) and Windsurf (`configs/windsurf.mcp.json`)

```json
{
  "mcpServers": {
    "hotpads-rental-scraper": {
      "command": "node",
      "args": ["/ABSOLUTE/PATH/TO/hotpads-rental-scraper-mcp/src/server.mjs"],
      "env": {
        "RAPIDAPI_KEY": "YOUR_RAPIDAPI_KEY"
      }
    }
  }
}
```

### VS Code (`configs/vscode.mcp.json`)

Copy `configs/vscode.mcp.json` into `.vscode/mcp.json`. VS Code prompts for `RAPIDAPI_KEY` securely instead of storing it in plaintext.

### Codex CLI (`configs/codex-cli.toml`)

```toml
[mcp_servers.hotpads-rental-scraper]
command = "node"
args = ["/ABSOLUTE/PATH/TO/hotpads-rental-scraper-mcp/src/server.mjs"]

[mcp_servers.hotpads-rental-scraper.env]
RAPIDAPI_KEY = "YOUR_RAPIDAPI_KEY"
```

### Python runtime alternative

Replace `"command": "node"` and `"src/server.mjs"` with `"command": "python3"` and `"python/hotpads_rental_mcp.py"` in any config above. Both runtimes expose the exact same four MCP tools and JSON-RPC 2.0 interface.

### OpenAI Responses API and Agents SDK

- Function-calling schema: `configs/chatgpt-responses-api.json`
- Python Agents SDK stdio script: `configs/openai-agents-sdk.py`
- Ready-to-run prompts: `prompts.md`

## Live sample output (verified 2026-12-24)

Request sent to `POST https://hotpads-rental-scraper.p.rapidapi.com/`:

```json
{
  "location": "austin-tx",
  "propertyType": "apartments-for-rent",
  "minPrice": 1400,
  "maxPrice": 3200,
  "minBeds": 1,
  "sortBy": "newest",
  "maxListings": 5,
  "includePhotos": true
}
```

Live HTTP 201 response (excerpt from 5 returned Austin, TX apartments; full sample in `examples/live-sample-listings.json`):

```json
{
  "source": "hotpads.com",
  "listing_id": "25hhzvh",
  "name": "Presidium Waterford",
  "address": "9127 Research Blvd, Austin, TX 78758",
  "city": "Austin",
  "state": "TX",
  "zipcode": "78758",
  "price_min": 1469,
  "price_max": 2869,
  "beds_min": 0,
  "beds_max": 2,
  "baths_min": 1,
  "sqft_min": 546,
  "is_verified": true,
  "units_available": 12,
  "phone": "1-737-327-8116",
  "listed_at": "2026-12-23T22:18:43.206000+00:00",
  "lead_score": 60,
  "url": "https://hotpads.com/presidium-waterford-austin-tx-78758-25hhzvh/pad"
}
```

## RapidAPI pricing and quotas

Prices checked from [Hotpads Rental Scraper on RapidAPI](https://rapidapi.com/benthepythondev0/api/hotpads-rental-scraper/pricing):

| Plan | Monthly price | Requests / month | Max listings / month (at 20/request) |
|---|---|---|---|
| BASIC | $0.00 | 10 (hard cap) | 200 |
| PRO | $4.99 | 1,500 | 30,000 |
| ULTRA | $29.99 | 12,000 | 240,000 |
| MEGA | $99.99 | 45,449 | 908,980 |

## Frequently asked questions

### Does this MCP server require a HotPads login or proxy pool?
No. Authentication uses your RapidAPI `x-rapidapi-key` header. The RapidAPI endpoint handles fetching and structuring public HotPads rental listings.

### How do I get pet fees, nearby schools, and move-in dates?
Set `includeDetails: true` on `search_hotpads_rentals`, or pass specific HotPads URLs to `get_hotpads_listing_details` (`mode: "direct_urls"`). That opens each listing page and populates `pet_policy`, `schools`, `available_date`, baths, square footage, amenities, description, and phone where HotPads publishes them.

### How do I watch only newly listed HotPads rentals?
Pass `sortBy: "newest"` and keep rows whose `listed_at` ISO timestamp is newer than your last poll. For scheduled automation without writing code, see the companion [n8n and Make workflow templates](https://github.com/benthepythondev00/hotpads-rental-scraper-n8n-make-templates).
