"""Verify public reads are scoped to the user's choice without contacting a provider."""
import os
import tempfile
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient
from bridge.server import app
from signed_in import signed


class PublicReads(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        state = patch.dict(os.environ, EIC_STATE_DIR=folder.name)
        state.start()
        self.addCleanup(state.stop)
        self.client = signed(TestClient(app, base_url="http://127.0.0.1:8714"))
        self.url = "/api/skills/public.literature"
        self.request = {"query": "wave absorption"}

    @patch("bridge.public.read")
    def test_no_outbound_call_without_matching_destination(self, read):
        for headers in ({}, {"X-EIC-Destination": "api.worldbank.org"},
                        {"X-EIC-Destination": "api.crossref.org", "Origin": "https://example.com"}):
            self.assertEqual(self.client.post(self.url, json=self.request, headers=headers).status_code, 403)
        read.assert_not_called()

    @patch("bridge.public.read")
    def test_scoped_call_and_error(self, read):
        headers = {"X-EIC-Destination": "api.crossref.org"}
        read.return_value = ({"message": {"items": [{"DOI": "10.1234/example", "title": ["Waves"]}]}},
                             "https://api.crossref.org/works", {})
        response = self.client.post(self.url, json=self.request, headers=headers)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["result"]["data"]["rows"][0]["title"], "Waves")
        read.side_effect = ValueError("Provider unavailable")
        failure = self.client.post(self.url, json=self.request, headers=headers)
        self.assertEqual(failure.status_code, 422)
        self.assertNotIn("result", failure.json())

    def test_reject_unexpected_parameters(self):
        denied = self.client.post(self.url, json={**self.request, "url": "https://example.com"})
        self.assertEqual(denied.status_code, 422)
        self.assertNotIn(self.request["query"], denied.text)
