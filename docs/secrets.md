# Secrets

No server in `servers.json` needs a secret yet. This repository is public: a token, a header value or a secret path never goes into `servers.json`, the plugin or a snippet.

## Pattern

The secret is read from a store at connect time and never written to a file or exported into the environment of every process.

1. Define the secret in the machine's global fnox config with `env = false`, as `GCP_SOURCE_CREDENTIALS` is. The definition holds the provider and the Vault path, never a value. Each machine has its own config: the Mac's file is managed by chezmoi, the dev VM's by its NixOS configuration, so the entry is added in both.

2. For an HTTP server, point the server's `headersHelper` at a script that prints the headers as JSON, with the token from `fnox get <NAME>`:

   ```json
   {"Authorization": "Bearer <token>"}
   ```

3. For a stdio server, start it as `fnox exec -- <command>`, so the secret exists only in that process.

4. Add the new path to `appRoles.dev-infrastructure-<host>.paths` in `assets/repositories/homelab-dev-infrastructure.yml` of github-infrastructure: the role reads `dev-infrastructure/data/gcp-dev-<host>` and the glob `pulumi-*`, not the whole mount. The Mac reads through its own Vault login.

## Requirements of the Helper

- `FNOX_PROFILE=dev` must be set where Claude Code runs. On the VM, `FNOX_CONFIG_DIR=/etc/fnox` and the Vault settings come from the NixOS configuration; on the Mac, `FNOX_PROFILE` and `VAULT_ADDR` come from the shell (`dot_zshenv` in the dotfiles repository), so a Claude Code started outside a terminal lacks them.
- Claude Code stops the helper after 10 s: a Vault call that stalls fails the connection.
- A helper script shipped in the plugin is referenced as `${CLAUDE_PLUGIN_ROOT}/<script>`.

## Rejected

- `${VAR}` expansion in `url` or `headers`: it needs the variable in the environment of every Claude Code process, on the Mac through `secrets.zsh` and on the VM through the user manager.
- A token in `servers.json` or the plugin: the repository is public.

## Open

`servers.json` accepts only `url`; `headersHelper` and stdio servers are not rendered yet (see `OPEN-QUESTIONS.md`).
