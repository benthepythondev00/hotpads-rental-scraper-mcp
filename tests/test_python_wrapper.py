import json
import pathlib
import sys
import unittest

REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "python"))

import hotpads_rental_mcp as mcp  # noqa: E402

SAMPLE_PATH = REPO_ROOT / "examples" / "live-sample-listings.json"


class TestHotpadsPythonMcp(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.sample = json.loads(SAMPLE_PATH.read_text(encoding="utf-8"))

    def test_live_sample_shape(self) -> None:
        self.assertEqual(len(self.sample), 5)
        self.assertEqual(self.sample[0]["source"], "hotpads.com")
        self.assertEqual(self.sample[0]["city"], "Austin")
        self.assertEqual(len(self.sample[0]), 39)

    def test_payload_builders(self) -> None:
        payload = mcp.build_search_payload({"location": "Austin-TX", "maxListings": 50, "sortBy": "newest"})
        self.assertEqual(payload["location"], "austin-tx")
        self.assertEqual(payload["maxListings"], 20)
        self.assertEqual(payload["sortBy"], "newest")

        direct = mcp.build_direct_urls_payload({"listingUrls": ["https://hotpads.com/presidium-waterford-austin-tx-78758-25hhzvh/pad"]})
        self.assertEqual(direct["mode"], "direct_urls")
        self.assertEqual(direct["maxListings"], 1)

    def test_filter_and_summary(self) -> None:
        leads = mcp.filter_and_rank_leads(
            self.sample,
            {"minLeadScore": 50, "verifiedOnly": True, "requirePhone": True, "minUnitsAvailable": 10},
        )
        self.assertEqual(len(leads), 2)
        self.assertEqual(leads[0]["lead_score"], 60)
        self.assertEqual(leads[0]["units_available"], 15)

        summary = mcp.summarize_market(self.sample, "austin-tx", "apartments-for-rent")
        self.assertEqual(summary["total_listings"], 5)
        self.assertEqual(summary["priced_listings"], 5)
        self.assertEqual(summary["min_rent"], 789)
        self.assertEqual(summary["median_rent"], 1469)
        self.assertEqual(summary["verified_count"], 2)
        self.assertEqual(summary["total_units_available"], 32)

    def test_jsonrpc_lifecycle(self) -> None:
        init_res = mcp.handle_jsonrpc_message({"jsonrpc": "2.0", "id": 1, "method": "initialize"})
        self.assertEqual(init_res["result"]["serverInfo"]["name"], "hotpads-rental-scraper-mcp")

        list_res = mcp.handle_jsonrpc_message({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
        self.assertEqual(len(list_res["result"]["tools"]), 4)

        call_res = mcp.handle_jsonrpc_message(
            {
                "jsonrpc": "2.0",
                "id": 3,
                "method": "tools/call",
                "params": {
                    "name": "find_top_hotpads_leads",
                    "arguments": {"location": "austin-tx", "minLeadScore": 50, "verifiedOnly": True},
                },
            },
            fetcher=lambda _payload: self.sample,
        )
        self.assertFalse(call_res["result"]["isError"])
        self.assertEqual(call_res["result"]["structuredContent"]["matched"], 2)

    def test_manifests_and_hygiene(self) -> None:
        server_json = json.loads((REPO_ROOT / "server.json").read_text(encoding="utf-8"))
        self.assertEqual(server_json["name"], "io.github.benthepythondev00/hotpads-rental-scraper-mcp")

        schema_json = json.loads((REPO_ROOT / "schema.jsonld").read_text(encoding="utf-8"))
        self.assertEqual(schema_json["@context"], "https://schema.org")
        self.assertEqual(schema_json["@graph"][0]["@type"], "SoftwareSourceCode")

        for path in REPO_ROOT.rglob("*"):
            if not path.is_file() or "__pycache__" in path.parts or ".git" in path.parts:
                continue
            rel = path.relative_to(REPO_ROOT).as_posix()
            if rel.startswith(("examples/", "tests/")):
                continue
            text = path.read_text(encoding="utf-8", errors="ignore")
            self.assertNotIn("\u2014", text, f"em dash found in {rel}")
            self.assertNotIn("\u2013", text, f"en dash found in {rel}")


if __name__ == "__main__":
    unittest.main()
