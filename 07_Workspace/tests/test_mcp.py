"""Exercise the real MCP client and stdio server as separate processes, offline."""
import asyncio
import json
from pathlib import Path
import sys
import threading
import unittest
from unittest.mock import patch

from mcp import Client, StdioServerParameters

from bridge.mcp_server import create_server
from bridge.registry import SKILLS, digest


def connection(*flags):
    server = StdioServerParameters(command=sys.executable, args=["-B", "-m", "bridge.mcp_server", *flags],
                                   cwd=Path(__file__).resolve().parents[1])
    return Client(server, read_timeout_seconds=20)


class StdioTests(unittest.IsolatedAsyncioTestCase):
    async def test_local_discovery_execution_and_errors(self):
        async with connection() as client:
            tools = {t.name: t for t in (await client.list_tools()).tools}
            self.assertEqual(set(tools), {s.name for s in SKILLS.values() if not s.destination and not s.persistent})
            self.assertEqual(tools["eic.racks"].input_schema, SKILLS["eic.racks"].inputs.model_json_schema())
            response = await client.call_tool("eic.racks", {"work": 39.25, "peak": 5.5, "step": 3})
            self.assertFalse(response.is_error)
            receipt = response.structured_content
            self.assertEqual(receipt, json.loads(response.content[0].text))
            self.assertEqual(receipt["result_sha256"], digest(receipt["result"]))
            rows = receipt["result"]["data"]["rows"]
            self.assertAlmostEqual(sum(r["assigned"] for r in rows), 39.25)
            bad = await client.call_tool("eic.racks", {"work": -1, "peak": 4})
            self.assertTrue(bad.is_error)
            self.assertIn("work", bad.content[0].text)
            hidden = await client.call_tool("public.indicator", {})
            self.assertTrue(hidden.is_error)
            self.assertIn("unavailable", hidden.content[0].text)

    async def test_many_who_wait_do_not_hold_up_an_answer_that_is_ready(self):
        there, begun = threading.Event(), []

        def answer(name, arguments, allow_public=False):
            if arguments["request"] == "wait":
                begun.append(1)
                there.wait(20)
            return {"result": arguments["request"]}

        with patch("bridge.mcp_server.execute", answer):
            async with Client(create_server(allow_memory=True)) as client:
                send = lambda text: client.call_tool("eic.request", {"request": text})
                waiting = [asyncio.create_task(send("wait")) for _ in range(60)]
                try:
                    ready = await asyncio.wait_for(send("ready"), 10)
                    self.assertEqual((ready.structured_content["result"], len(begun)), ("ready", 60))
                finally:
                    there.set()
                await asyncio.gather(*waiting)

    async def test_public_opt_in_discovery_only(self):
        async with connection("--public-data", "--project-memory") as client:
            tools = {t.name: t for t in (await client.list_tools()).tools}
            self.assertEqual(set(tools), set(SKILLS))
            self.assertFalse(tools["eic.learn"].annotations.read_only_hint)
            self.assertTrue(tools["eic.memory"].annotations.read_only_hint)
            for name, skill in SKILLS.items():
                self.assertEqual(tools[name].annotations.open_world_hint, bool(skill.destination))
                if skill.destination:
                    self.assertIn(skill.destination, tools[name].description)
