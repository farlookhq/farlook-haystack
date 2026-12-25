import os
import unittest
from unittest.mock import patch

import farlook_haystack as api

URL = "https://example.org/"


class TestTools(unittest.IsolatedAsyncioTestCase):
    @patch.dict(os.environ, FARLOOK_API_KEY="test")
    @patch.object(api, "Farlook")
    async def test_framework(self, sdk):
        client = sdk.return_value
        client.search.return_value = {
            "results": [{"title": "Title", "url": URL, "content": "Intro"}]
        }
        client.extract.return_value = {
            "data": [{"url": URL, "content": {"markdown": "# Title"}}]
        }
        out = api.FarlookSearch().run("topic")["documents"]
        self.assertEqual(out[0].meta["url"], URL)
        self.assertEqual(
            api.FarlookExtract().run(URL)["documents"][0].content, "# Title"
        )
        client.search.return_value = {"results": []}
        self.assertEqual(api.FarlookSearch().run("topic"), {"documents": []})
        client.search.assert_any_call("topic", max_results=3)
        client.extract.assert_any_call(URL, formats=["markdown"])

    def test_invalid_inputs(self):
        with self.assertRaises(ValueError):
            api._search("  ")
        with self.assertRaises(ValueError):
            api._extract("file:///etc/hosts")

    @patch.dict(os.environ, clear=True)
    def test_missing_key(self):
        with self.assertRaises(KeyError):
            api._web()

    @patch.dict(os.environ, FARLOOK_API_KEY="test")
    @patch.object(api, "Farlook")
    async def test_history(self, sdk):
        args = {"url": URL, "start": "2026-01-01", "end": "2026-01-03"}
        diff = {"url": URL, "from": "earlier", "to": "later", "diff": "+ new"}
        client = sdk.return_value
        # Independent Haystack components may execute in either order.
        client.rewind.side_effect = lambda url, *, formats, **kwargs: (
            {"timeline": ["capture"]} if formats == ["timeline"] else {**diff, "request_id": "id"}
        )
        from haystack import Pipeline

        pipeline = Pipeline()
        pipeline.add_component("history", api.FarlookTimeline())
        pipeline.add_component("comparison", api.FarlookCompare())
        result = pipeline.run({"history": {"url": URL}, "comparison": args})
        self.assertEqual(result["history"]["captures"], ["capture"])
        document = result["comparison"]["documents"][0]
        self.assertEqual(document.content, "+ new")
        self.assertEqual(document.meta["to"], "later")
        client.rewind.assert_any_call(URL, formats=["timeline"])
        client.rewind.assert_any_call(
            URL,
            snapshot_as_of=args["start"],
            compare_as_of=args["end"],
            formats=["diff"],
        )
        client.extract.assert_not_called()

    def test_reject_invalid_bounds(self):
        for limit in (-1, 11, 1.5, True):
            with self.assertRaises(ValueError):
                api._search("topic", limit)
        for cutoff in ("2025-02-29", "2026-01-01", "20270101"):
            with self.assertRaises(ValueError):
                api._compare(URL, "2026-01-01", cutoff)
        with self.assertRaises(ValueError):
            api._extract("https://user:password@example.org/")

    @patch.dict(os.environ, FARLOOK_API_KEY="test")
    @patch.object(api, "Farlook")
    def test_limits(self, sdk):
        sdk.return_value.search.return_value = {"results": []}
        self.assertEqual(api._search("topic", 7), [])
        sdk.return_value.search.assert_called_once_with("topic", max_results=7)
