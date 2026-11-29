# Open Questions

Decisions the owner has not made and work that is deferred.

## Decisions

- OpenCode: its `mcp` configuration differs between schema versions; decide the version, then add a renderer.

## Deferred Work

- Servers that need a secret: `headersHelper` and stdio servers in `servers.json` and the renderers (`docs/secrets.md`).
- Check that the `github` marketplace source works from a clean machine; the `directory` source is verified.
- Manage the Claude Code entries (`extraKnownMarketplaces` and `enabledPlugins` in `~/.claude/settings.json`) and the snippets of other agents on the Mac and the dev VM through the dotfiles repository; the entries are not in the dotfiles repository yet.
- Confirm that a commit outside `plugins/mcp-servers/` does not matter for updates once the repository is pushed.
