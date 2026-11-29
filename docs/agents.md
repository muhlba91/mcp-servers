# Other Agents

MCP clients have no common configuration format and no common plugin format: each agent reads its own file with its own keys. `servers.json` is the common source; `scripts/render.py` renders it per agent.

| Agent | Mechanism | File |
| --- | --- | --- |
| Claude Code | Plugin from this repository's marketplace | `~/.claude/settings.json` |
| Codex | `mcp_servers` tables | `~/.codex/config.toml` |
| Gemini CLI | `mcpServers` key with `httpUrl` | `~/.gemini/settings.json` |

The renderer prints a snippet and never edits an agent's file, because these files also hold settings and state of the agent.

## Codex

Print the tables and append them to `~/.codex/config.toml`:

```bash
python3 -m scripts.render print codex
```

Alternatively add a server with the CLI; see `codex mcp add --help` for the options.

## Gemini CLI

Print the key and merge it into `~/.gemini/settings.json`:

```bash
python3 -m scripts.render print gemini
```

`httpUrl` selects the streamable HTTP transport; `url` would select SSE. Check the result with `/mcp` in a session (documented in the Gemini CLI MCP guide).

## Orchestrators

An orchestrator such as Paseo runs an agent's own CLI as the user, so the agent reads its own configuration; not verified per orchestrator.

## Keep the Files in Sync

Merge a snippet with a script that owns only the `mcp_servers` or `mcpServers` key and leaves the rest of the file alone, for example a `modify_` script in chezmoi. Do not manage an agent's whole configuration file when the agent rewrites it.

## Not Yet Supported

OpenCode is missing: its documentation shows two `mcp` schemas (a flat `mcp` map and an `mcp.servers` map), so the renderer waits for a decision on the version to target (see `OPEN-QUESTIONS.md`).
