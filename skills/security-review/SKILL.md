---
name: security-review
description: "Run a read-only security review of a host, repo, PR, or service: verify public internet exposure, trust boundaries, auth, secrets, and runtime config with concrete command evidence. Use for /security-review, 'security check', 'check exposure', or 'audit security'."
disable-model-invocation: true
---

# Security review

Audit a host, repository, pull request, or running service for real security exposure and trust-boundary bugs. Every finding must be backed by concrete evidence from live inspection, config reads, or a reproducible proof. Report findings and ranked fixes; do not modify production state or weaken controls during a review.

Open a checklist with one entry per phase before starting:

1. Scope & threat model
2. Surface inventory
3. Deep-dive checks
4. Verify findings
5. Report & remediation plan

## Phase 1: Scope & threat model

Identify what is being reviewed (one or both may apply):

- **Host / infrastructure exposure:** bare-metal dev box, VM, container host, Tailscale/VPN gateway, or cluster node.
- **Code / PR / service review:** repository, branch diff, API, web app, CLI, or agent skill/plugin.

State the trust boundary explicitly before gathering data (for example: "nothing reachable from the public internet except Tailscale WireGuard; tailnet-only services are acceptable", or "unauthenticated callers may hit `/api/public/*`, everything else requires tenant-scoped auth"). Never assume a firewall, reverse proxy, or auth middleware exists — verify it live.

## Phase 2: Surface inventory

### Host / network surface (when reviewing a machine)

Gather ground truth directly from the host rather than relying on memory or docs:

1. **Network interfaces, routes, and public IP:** inspect `ip -br a`, `ip r`, and check whether a public IPv4/IPv6 address is bound directly on the host or routed via NAT.
2. **Listening sockets (host namespace vs container namespaces):** inspect `ss -tulnwp`. Distinguish:
   - Loopback-only (`127.0.0.1`, `[::1]`)
   - VPN/tailnet-bound (e.g. `100.x.y.z%tailscale0`, `fd7a:...%tailscale0`)
   - LAN/private-interface bound
   - Wildcard (`0.0.0.0`, `[::]`) or direct public-IP bound
   Verify whether a wildcard listener seen in `ps` lives inside an isolated container/pod network namespace (compare the process network namespace symlink against PID 1 via `lsns -t net`) or on the host namespace.
3. **Firewall & packet filter state:** inspect `ufw status verbose`, `iptables -S` / `ip6tables -S`, and `nft list ruleset`. Check the actual kernel default `INPUT` and `FORWARD` policies (`ACCEPT` vs `DROP`) and rule order — do not confuse an enabled systemd unit (`ufw.service active`) with an active firewall (`ufw status: inactive`). Check Docker's `DOCKER-USER` / `DOCKER-FORWARD` chains, because published Docker ports on wildcard interfaces bypass UFW's `INPUT` chain.
4. **Containers & Kubernetes:** inspect every container's network mode and published port bindings (`docker ps`, `docker inspect` for `HostConfig.NetworkMode` and `NetworkSettings.Ports`), plus any `LoadBalancer`, `NodePort`, `ExternalIP`, or `Ingress` resources. Flag `network_mode: host` and wildcard host-port publications.
5. **Tunnels, proxies, and overlay meshes:** check `tailscale status`, `tailscale serve status --json`, `tailscale funnel status`, and `tailscale debug prefs` (`RunSSH`, `AdvertiseRoutes`, `ShieldsUp`, `AllowFunnel`). Confirm whether Tailscale Funnel is actually enabled on any port (do not misread `tailscale funnel status` echoing tailnet-only Serve entries as public Funnel — verify `"AllowFunnel"` in JSON). Check running processes and user/system systemd units for reverse-tunnel daemons, port-forwarding proxies, web servers, or webhook relays (`autossh`, `socat`, `stunnel`, `caddy`, `nginx`, `traefik`, or third-party HTTP/TCP tunnel agents).
6. **SSH & accounts:** inspect effective SSH config (`sshd -T` and the sshd drop-in directory): `PermitRootLogin`, `PasswordAuthentication`, `KbdInteractiveAuthentication`, `PubkeyAuthentication`, `AuthenticationMethods`, `ListenAddress`, `AllowTcpForwarding`, `GatewayPorts`, `MaxAuthTries`. Check recent SSH auth logs (`journalctl -u ssh`) for active internet scanning or unexpected logins, count keys in each interactive user's SSH authorized keys file, confirm root has no SSH keys, and list local accounts with interactive login shells via `getent passwd`.

### Code / PR / service surface (when reviewing software)

Inspect the diff or codebase across focused security lenses (fan out read-only subagents for large scopes per **swarm** or **self-review**):

- **Authn / Authz & tenancy:** missing auth checks, broken object-level authorization (IDOR), privilege escalation, hardcoded dev-auth flags left on outside localhost, weak token verification or non-constant-time secret comparison.
- **Untrusted input & injection:** SQL, shell/command execution (`shell=True`, unquoted interpolation), SSRF, path traversal (`..` / symlink escapes), XSS, template/prompt injection, deserialization.
- **Secrets & data leaks:** credentials, tokens, private keys, `.env` files, or PII committed to git, logged to stdout/stderr, embedded in client bundles, or exposed via error messages/debug endpoints.
- **Crypto & transport:** plaintext sensitive traffic, disabled TLS verification, weak/static keys or nonces, predictable tokens.
- **Dependencies, build & supply chain:** unpinned download-and-execute commands, untrusted scripts, over-broad CI permissions, fork PR privilege escalation.

## Phase 3: Deep-dive checks & evidence

Apply **principle-prove-it-works** and **blast-radius** discipline:

1. **No speculative filler.** Every reported risk names the exact asset (`host:port`, `file:line`, config key, or container), the real precondition, and what an attacker on the untrusted side of the boundary can actually reach.
2. **Separate confirmed exposure from defense-in-depth gaps.** Example:
   - *Active exposure:* UFW inactive with `INPUT ACCEPT` while `sshd` listens on all interfaces (port 22) on a public IP (confirmed by live internet preauth hits in `journalctl -u ssh`).
   - *Cleared:* Tailscale Serve endpoints bound strictly to `tailscale0` with no `AllowFunnel` entries, and all Docker published ports bound to `127.0.0.1`.
   - *Defense-in-depth:* SSH still bound to all interfaces on port 22 behind the firewall, no brute-force blocker if port 22 stays open, or stale Tailscale Serve routes serving old directories.
3. **Never leak secrets into output.** Redact keys, tokens, session cookies, and private user data when quoting configs or logs.
4. **Never expose anything publicly while testing.** Warn the user explicitly before opening any port, tunnel, Funnel, webhook, or public deployment.

## Phase 4: Report & remediation plan

Deliver a concise, scannable security report structured in this order:

1. **Verdict (1–2 lines):** is anything exposed to the open web / untrusted boundary right now?
2. **Confirmed exposures / findings (highest severity first):** severity (`Critical` / `High` / `Medium` / `Low`), exact asset/evidence, impact, and concrete fix.
3. **Verified safe / cleared surface:** what was checked and confirmed isolated (e.g., loopback-only Docker ports, tailnet-only Serve routes, key-only SSH).
4. **Hardening / follow-up recommendations:** ranked by leverage, clearly separated from urgent blockers. If this is a bare-metal host needing firewall/SSH lockdown, point to **`/lockdown-baremetal`** to apply and verify the hardening safely.
