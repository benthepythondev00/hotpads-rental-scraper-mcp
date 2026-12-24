"""Connect Hotpads Rental Scraper MCP to the OpenAI Agents SDK over stdio."""
from __future__ import annotations

import asyncio
import os
import pathlib

from agents import Agent, Runner
from agents.mcp import MCPServerStdio


async def main() -> None:
    repo_root = pathlib.Path(__file__).resolve().parents[1]
    server_script = str(repo_root / "src" / "server.mjs")
    env = {"RAPIDAPI_KEY": os.environ["RAPIDAPI_KEY"]}

    async with MCPServerStdio(
        name="hotpads-rental-scraper",
        params={"command": "node", "args": [server_script], "env": env},
    ) as server:
        agent = Agent(
            name="HotPads Rental Analyst",
            instructions="Use Hotpads Rental Scraper MCP tools to research US rental listings and return concise tables.",
            mcp_servers=[server],
        )
        result = await Runner.run(
            agent,
            "Summarize the newest apartments for rent in austin-tx between $1,400 and $3,200.",
        )
        print(result.final_output)


if __name__ == "__main__":
    asyncio.run(main())
