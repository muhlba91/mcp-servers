"""Tests of scripts/render.py."""

import json
import tempfile
import unittest
from pathlib import Path

from scripts import render

SERVERS = {"example": {"url": "https://example.org/mcp"}}


class TestRender(unittest.TestCase):
    """Tests of the renderers."""

    def test_claude(self):
        body = json.loads(render.render_claude(SERVERS))
        self.assertEqual(
            body,
            {
                "mcpServers": {
                    "example": {"type": "http", "url": "https://example.org/mcp"}
                }
            },
        )

    def test_codex(self):
        self.assertEqual(
            render.render_codex(SERVERS),
            '[mcp_servers.example]\nurl = "https://example.org/mcp"\n',
        )

    def test_gemini(self):
        body = json.loads(render.render_gemini(SERVERS))
        self.assertEqual(
            body, {"mcpServers": {"example": {"httpUrl": "https://example.org/mcp"}}}
        )

    def test_servers_are_sorted(self):
        servers = {
            "b": {"url": "https://b.example.org"},
            "a": {"url": "https://a.example.org"},
        }
        self.assertEqual(
            list(json.loads(render.render_claude(servers))["mcpServers"]), ["a", "b"]
        )


class TestLoad(unittest.TestCase):
    """Tests of the servers file validation."""

    def load(self, servers):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "servers.json"
            path.write_text(json.dumps({"servers": servers}))
            return render.load_servers(path)

    def test_valid(self):
        self.assertEqual(self.load(SERVERS), SERVERS)

    def test_rejects_http(self):
        with self.assertRaises(ValueError):
            self.load({"example": {"url": "http://example.org/mcp"}})

    def test_rejects_unknown_keys(self):
        with self.assertRaises(ValueError):
            self.load({"example": {"url": "https://example.org/mcp", "command": "npx"}})

    def test_rejects_invalid_name(self):
        with self.assertRaises(ValueError):
            self.load({"Example": {"url": "https://example.org/mcp"}})

    def test_rejects_empty(self):
        with self.assertRaises(ValueError):
            self.load({})


class TestRepository(unittest.TestCase):
    """Tests of the plugin file check."""

    def test_plugin_files_are_consistent(self):
        self.assertEqual(render.check(), [])

    def test_stale_mcp_file_is_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / ".claude-plugin").mkdir()
            plugin = root / "plugins" / "p" / ".claude-plugin"
            plugin.mkdir(parents=True)
            (root / "servers.json").write_text(json.dumps({"servers": SERVERS}))
            (root / ".claude-plugin" / "marketplace.json").write_text(
                json.dumps({"plugins": [{"name": "p", "source": "./plugins/p"}]})
            )
            (plugin / "plugin.json").write_text(
                json.dumps({"name": "p", "version": "1.0.0"})
            )
            (root / "plugins" / "p" / ".mcp.json").write_text("{}\n")
            problems = render.check(root)
            self.assertEqual(len(problems), 2)
            self.assertTrue(any("out of date" in p for p in problems))
            self.assertTrue(any("remove version" in p for p in problems))


if __name__ == "__main__":
    unittest.main()
