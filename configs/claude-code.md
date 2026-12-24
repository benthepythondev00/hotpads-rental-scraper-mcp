# Add Hotpads Rental Scraper MCP to Claude Code

## Node.js runtime (recommended)

```bash
claude mcp add hotpads-rental-scraper \
  -e RAPIDAPI_KEY=YOUR_RAPIDAPI_KEY \
  -- node "/ABSOLUTE/PATH/TO/hotpads-rental-scraper-mcp/src/server.mjs"
```

## Python runtime

```bash
claude mcp add hotpads-rental-scraper \
  -e RAPIDAPI_KEY=YOUR_RAPIDAPI_KEY \
  -- python3 "/ABSOLUTE/PATH/TO/hotpads-rental-scraper-mcp/python/hotpads_rental_mcp.py"
```

Verify registration:

```bash
claude mcp list
```
