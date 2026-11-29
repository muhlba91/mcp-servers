# MCP Servers (Read Me First)

The owner's MCP servers, defined once and rendered for Claude Code (a plugin and marketplace) and for other agents (configuration snippets). The repository is public, so it never holds a secret.

## Layout

- `servers.json`: the single source of the servers
- `.claude-plugin/marketplace.json`: the marketplace `muhlba91`
- `plugins/mcp-servers/`: the plugin; `.mcp.json` is generated, never edited
- `scripts/render.py`, `tests/`, `Makefile`: renderer, consistency check, their tests and the quality gate (`make check`)
- `.github/`: CODEOWNERS and the workflows
- `docs/`: `agents.md` for other agents, `secrets.md` for servers that need a secret
- `OPEN-QUESTIONS.md`: decisions the owner has not made and deferred work
- `llms.txt`: machine-readable index

The README has Layout, Servers, Install and Add a Server sections instead of the IaC skeleton's middle, because the repository is a catalog.

## Boundaries

- Edit `servers.json`, then run `make render`; never edit a generated file.
- Keep `version` out of `plugin.json`: without it, the commit SHA is the version (`make render-check` fails otherwise).
- No secret, token, header value or private URL anywhere in the repository; see `docs/secrets.md`.
- The renderer prints snippets for other agents and never edits an agent's own configuration file.
- Claim a field of an agent's schema only after checking its current documentation.

## Working Rules

- Write in the owner's style: use the `style-write` skill, from the style guide, before creating a file or text.
- Run `make check` when a change is finished (`mise exec -- make check` when the pinned tools are not on PATH).
- After a large change, review it in a separate pass before calling it done.
- Commit and push only when asked. Commits are Conventional Commits, lowercase, imperative, without a trailing period (`.conform.yaml`), and carry no attribution.
