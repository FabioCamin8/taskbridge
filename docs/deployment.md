# Deployment

Values in angle brackets are placeholders: `<gateway>` is the host running the gateway container,
`<node-host>` each host running a node.

```text
web clients ─► MCP portal (optional, OAuth) ─► tunnel ─► <gateway>:8013/mcp   (Bearer MCP token)
harnesses on node hosts ─────────────────────────────────► <gateway>:8013/mcp   (Bearer MCP token)
node on each <node-host> ─ outbound long-poll ───────────► <gateway>:8013/node/* (Bearer node token)
```

## Gateway

1. Copy `Dockerfile`, `.dockerignore` and `taskbridge/` (e.g. `git archive <sha> Dockerfile .dockerignore taskbridge`)
   next to a compose file like `deploy/gateway/compose.yaml`; bind the port to a LAN or VPN address only.
2. `tokens.env` (0600): `TASKBRIDGE_MCP_TOKEN`, `TASKBRIDGE_NODE_TOKEN` and/or `TASKBRIDGE_NODE_TOKENS`,
   optionally the Telegram variables ([reference](reference.md#notifications)).
3. Firewall: allow port 8013 only from the node hosts and the tunnel connector
   (example: `deploy/gateway/taskbridge.nft`; apply with `nft -f`, so Docker's own rules stay).
4. `docker compose up -d --build`.

## Node

System service (root harnesses):

```bash
git worktree add --detach /root/.local/share/taskbridge/app <sha>     # or git archive
cp deploy/node.example.json ~/.config/taskbridge/node.json # gateway URL, targets, cwd
install -m 600 /dev/null ~/.config/taskbridge/tokens.env              # TASKBRIDGE_NODE_TOKEN=...
cp deploy/taskbridge-node.service /etc/systemd/system/ && systemctl enable --now taskbridge-node
```

User service (harnesses owned by another user): `deploy/taskbridge-node.user.service` →
`~/.config/systemd/user/taskbridge-node.service`, `loginctl enable-linger <user>`,
`systemctl --user enable --now taskbridge-node`.

Keys a harness needs (e.g. `DEEPSEEK_API_KEY` for DSH) go in the same 0600 `tokens.env`; the runner
passes the environment to harnesses except the node token.

Nodes on other networks: [multi-host.md](multi-host.md).

## Portal (optional)

To reach TaskBridge from web clients, register the gateway as an upstream server of an MCP portal.
For Cloudflare: [cloudflare-setup.md](cloudflare-setup.md); `deploy/register-portal.sh` automates it.

## Rollback

Remove the server from the portal; `docker compose down` on the gateway and drop its firewall table;
`systemctl [--user] disable --now taskbridge-node` on each node host; restore the backups of any
harness MCP configs you changed ([clients.md](clients.md)).
