import unittest
from types import SimpleNamespace
from unittest.mock import patch

import httpx

from src.clients import ollama


class ModelAvailabilityTests(unittest.TestCase):
    def setUp(self):
        self.settings = SimpleNamespace(
            ollama_base_url="http://ollama:11434",
            ollama_model="llama3.2",
        )
        self.settings_patch = patch.object(ollama, "settings", self.settings)
        self.settings_patch.start()
        self.addCleanup(self.settings_patch.stop)

    @patch("src.clients.ollama.httpx.get")
    def test_available_when_default_latest_tag_is_installed(self, get):
        get.return_value = httpx.Response(
            200,
            json={"models": [{"name": "llama3.2:latest"}]},
            request=httpx.Request("GET", "http://ollama:11434/api/tags"),
        )

        self.assertTrue(ollama.is_model_available())
        get.assert_called_once_with(
            "http://ollama:11434/api/tags",
            timeout=3.0,
        )

    @patch("src.clients.ollama.httpx.get")
    def test_unavailable_when_configured_model_is_not_installed(self, get):
        get.return_value = httpx.Response(
            200,
            json={"models": [{"name": "llama3.1:latest"}]},
            request=httpx.Request("GET", "http://ollama:11434/api/tags"),
        )

        self.assertFalse(ollama.is_model_available())

    @patch("src.clients.ollama.httpx.get", side_effect=httpx.ConnectError("offline"))
    def test_unavailable_when_ollama_cannot_be_reached(self, _get):
        self.assertFalse(ollama.is_model_available())


if __name__ == "__main__":
    unittest.main()
