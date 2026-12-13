# MCP Servers

[![License](https://img.shields.io/github/license/muhlba91/mcp-servers?style=for-the-badge)](LICENSE.md)
[![Build status](https://img.shields.io/github/actions/workflow/status/muhlba91/mcp-servers/verify.yml?style=for-the-badge)](https://github.com/muhlba91/mcp-servers/actions/workflows/verify.yml)
[![OpenSSF Scorecard](https://api.scorecard.dev/projects/github.com/muhlba91/mcp-servers/badge?style=for-the-badge)](https://scorecard.dev/viewer/?uri=github.com/muhlba91/mcp-servers)

This repository contains the owner's MCP servers once in `servers.json`, as a Claude Code plugin and as configuration snippets for other agents.

---

## Requirements

- [mise](https://mise.jdx.dev)

## Layout

| Path | Content |
| --- | --- |
| `servers.json` | The servers: the single source. |
| `.claude-plugin/marketplace.json` | The marketplace `muhlba91` with one plugin. |
| `plugins/mcp-servers/` | The Claude Code plugin; its `.mcp.json` is generated from `servers.json`. |
| `scripts/render.py` | Renders and checks the generated files, and prints the snippets of other agents. |
| `Makefile`, `tests/` | Quality gate (`make check`) and tests of the renderer. |
| `docs/agents.md` | Use the servers in Codex and Gemini CLI. |
| `docs/secrets.md` | How a server that needs a secret is added. |
| `LICENSE.md` | AGPL-3.0. |
| `AGENTS.md`, `CLAUDE.md`, `llms.txt`, `OPEN-QUESTIONS.md` | Working rules for agents (`CLAUDE.md` links to `AGENTS.md`), the machine-readable index and open decisions. |

## Servers

| Server | URL | Authentication |
| --- | --- | --- |
| `ops-read` | `https://proxy.ai.home.muehlbachler.io/toolset/ops-read/mcp` | OAuth (LiteLLM) |
| `dev-read` | `https://proxy.ai.home.muehlbachler.io/toolset/dev-read/mcp` | OAuth (LiteLLM) |
| `dev-write` | `https://proxy.ai.home.muehlbachler.io/toolset/dev-write/mcp` | OAuth (LiteLLM) |
| `home-read` | `https://proxy.ai.home.muehlbachler.io/toolset/home-read/mcp` | OAuth (LiteLLM) |
| `home-write` | `https://proxy.ai.home.muehlbachler.io/toolset/home-write/mcp` | OAuth (LiteLLM) |

## Install

### Claude Code

Add this to `~/.claude/settings.json`. Claude Code clones the marketplace in the background after a session starts, and the plugin loads after a reload or the next start:

```json
{
  "extraKnownMarketplaces": {
    "muhlba91": {
      "source": {
        "source": "github",
        "repo": "muhlba91/mcp-servers"
      },
      "autoUpdate": true
    }
  },
  "enabledPlugins": {
    "mcp-servers@muhlba91": true
  }
}
```

The servers appear as `plugin:mcp-servers:<name>` in `claude mcp list`, and their tools as `mcp__plugin_mcp-servers_<name>__<tool>`; use these names in permission rules. `autoUpdate` is needed because third-party marketplaces do not update automatically by default. The plugin has no `version`, so Claude Code uses the commit SHA as the version. A non-interactive run (`claude -p`) needs `CLAUDE_CODE_SYNC_PLUGIN_INSTALL=1` to load the plugin on its first start.

The CLI does the same in two commands:

```bash
claude plugin marketplace add muhlba91/mcp-servers
claude plugin install mcp-servers@muhlba91
```

### Other Agents

Print the snippet of an agent and merge it into the agent's configuration, as described in [`docs/agents.md`](docs/agents.md):

```bash
python3 -m scripts.render print codex
python3 -m scripts.render print gemini
```

## Add a Server

1. Add the server to `servers.json`: a lowercase name and an `https` `url`.
2. Run `make render` to regenerate `plugins/mcp-servers/.mcp.json`.
3. Add a row to the Servers table.
4. If the server needs a secret, follow [`docs/secrets.md`](docs/secrets.md).

---

## Continuous Integration and Automations

- GitHub Actions: conform, linters, generated files check, tests, secret scan, dependency review, CodeQL and Scorecard
- Renovate Bot: updates actions, pre-commit hooks and tools

## Development

Tool versions (Python, actionlint, ruff, gitleaks, pre-commit, rumdl) are managed with mise: run `mise trust` and `mise install` once, then use `make check` and `make secrets`. Run `pre-commit install --install-hooks -t pre-commit -t commit-msg` for the commit hooks, including the secret scan.
