"""Render the agent configurations from servers.json and check the plugin files."""

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SERVERS = ROOT / "servers.json"
PLUGIN_DIR = ROOT / "plugins" / "mcp-servers"
CLAUDE_MCP = PLUGIN_DIR / ".mcp.json"

NAME = re.compile(r"[a-z][a-z0-9-]*")
TARGETS = ("claude", "codex", "gemini")


def load_servers(path=SERVERS):
    """Return the servers of the source file; raise ValueError on an invalid entry.

    path: the servers file"""
    servers = json.loads(Path(path).read_text()).get("servers")
    if not isinstance(servers, dict) or not servers:
        raise ValueError("servers.json: no servers")
    for name, spec in servers.items():
        if not NAME.fullmatch(name):
            raise ValueError(f"servers.json: invalid server name: {name}")
        url = spec.get("url")
        if not isinstance(url, str) or not url.startswith("https://"):
            raise ValueError(f"servers.json: {name}: url must be https")
        unknown = set(spec) - {"url"}
        if unknown:
            raise ValueError(f"servers.json: {name}: unknown keys: {sorted(unknown)}")
    return servers


def render_claude(servers):
    """Render the plugin's .mcp.json.

    servers: the validated servers by name"""
    body = {
        "mcpServers": {
            n: {"type": "http", "url": s["url"]} for n, s in sorted(servers.items())
        }
    }
    return json.dumps(body, indent=2) + "\n"


def render_codex(servers):
    """Render tables for the mcp_servers section of ~/.codex/config.toml.

    servers: the validated servers by name"""
    tables = [
        f"[mcp_servers.{n}]\nurl = {json.dumps(s['url'])}\n"
        for n, s in sorted(servers.items())
    ]
    return "\n".join(tables)


def render_gemini(servers):
    """Render the mcpServers key of ~/.gemini/settings.json (httpUrl is streamable HTTP).

    servers: the validated servers by name"""
    body = {
        "mcpServers": {n: {"httpUrl": s["url"]} for n, s in sorted(servers.items())}
    }
    return json.dumps(body, indent=2) + "\n"


RENDERERS = {"claude": render_claude, "codex": render_codex, "gemini": render_gemini}


def check(root=ROOT):
    """Return the problems of the plugin files; an empty list means they are consistent.

    root: the repository root"""
    problems = []
    marketplace = json.loads((root / ".claude-plugin" / "marketplace.json").read_text())
    for plugin in marketplace.get("plugins", []):
        source = root / plugin["source"]
        manifest = source / ".claude-plugin" / "plugin.json"
        if not manifest.is_file():
            problems.append(f"marketplace: no plugin manifest at {plugin['source']}")
            continue
        data = json.loads(manifest.read_text())
        if data.get("name") != plugin["name"]:
            problems.append(
                f"plugin name {data.get('name')} differs from the marketplace entry {plugin['name']}"
            )
        if "version" in data:
            problems.append(
                "plugin.json: remove version, so the commit sha is the version"
            )
        expected = render_claude(load_servers(root / "servers.json"))
        mcp = source / ".mcp.json"
        if not mcp.is_file() or mcp.read_text() != expected:
            problems.append(f"{mcp.relative_to(root)} is out of date: run make render")
    if not marketplace.get("plugins"):
        problems.append("marketplace: no plugins")
    return problems


def main(argv=None):
    """Run the command line.

    argv: the arguments, or None for sys.argv"""
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("render", help="write the plugin's .mcp.json")
    show = sub.add_parser("print", help="print the configuration of an agent")
    show.add_argument("target", choices=TARGETS)
    sub.add_parser("check", help="fail when the plugin files are inconsistent")
    args = parser.parse_args(argv)

    if args.command == "render":
        CLAUDE_MCP.write_text(render_claude(load_servers()))
    elif args.command == "print":
        sys.stdout.write(RENDERERS[args.target](load_servers()))
    else:
        problems = check()
        for problem in problems:
            print(problem, file=sys.stderr)
        return 1 if problems else 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
