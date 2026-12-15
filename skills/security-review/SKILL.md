---
name: security-review
description: "Run a read-only defense-in-depth security review of a host, repo, PR, or service: verify public exposure, trust domains, hardware-backed identity, firewall/Docker/Tailscale isolation, telemetry health, backup separation, auth, and secrets with concrete evidence. Use for /security-review, 'security check', 'check exposure', or 'audit security'."
disable-model-invocation: true
---

# Security review

Audit a host, repository, pull request, or running service for real security exposure and trust-boundary bugs. Every finding must be backed by concrete evidence from live inspection, config reads, or a reproducible proof. Report findings and ranked fixes; do not modify production state or weaken controls during a review.

**Core principle:** no single compromised system or credential should grant unrestricted access to the rest of the environment.

Open a checklist with one entry per phase before starting:

1. Scope, threat model & trust domains
2. Surface inventory
3. Deep-dive checks & evidence
4. Report, control matrix & remediation plan

## Phase 1: Scope, threat model & trust domains

Identify what is being reviewed (one or both may apply):

- **Host / infrastructure exposure:** bare-metal dev box, VM, container host, Tailscale/VPN gateway, backup host, or cluster node.
- **Code / PR / service review:** repository, branch diff, API, web app, CLI, or agent skill/plugin.

Before gathering data, state explicitly:

1. **Trust domains & boundaries:** what separates untrusted/public networks, employee/workstation networks, public-facing workloads, critical production/signing/database workloads, and backup infrastructure.
2. **Independent trust enforcement:** being inside a protected network, home firewall, or VPN does not implicitly authorize access to production — each boundary must enforce its own authentication and policy.
3. **Physical separation vs data integrity:** separating networks reduces blast radius, but upstream or external endpoints (APIs, RPCs, webhooks, feeds) can still return malformed or malicious data; check validation and authorization separately.

Never assume a firewall, reverse proxy, EDR, backup, or auth middleware is active — verify it live.

## Phase 2: Surface inventory

### Host / network surface (when reviewing a machine)

Gather ground truth directly from the host rather than relying on memory or docs:

1. **Network interfaces, routes, and public IP:** inspect `ip -br a`, `ip r`, and check whether a public IPv4/IPv6 address is bound directly on the host or routed via NAT. Identify secondary private/LAN interfaces and container bridges that could enable lateral movement.
2. **Listening sockets (host vs container namespaces):** inspect `ss -tulnwp`. Distinguish:
   - Loopback-only (`127.0.0.1`, `[::1]`)
   - VPN/tailnet-bound (e.g. `100.x.y.z%tailscale0`, `fd7a:...%tailscale0`)
   - LAN/private-interface bound
   - Wildcard (`0.0.0.0`, `[::]`) or direct public-IP bound
   Verify whether a wildcard listener seen in `ps` lives inside an isolated container/pod network namespace (compare network namespaces via `lsns -t net`) or on the host namespace.
3. **Firewall, packet filter & egress posture:** inspect `ufw status verbose`, `iptables -S` / `ip6tables -S`, and `nft list ruleset`.
   - Check actual kernel default `INPUT` and `FORWARD` policies (`ACCEPT` vs `DROP`) and rule order — do not confuse an enabled systemd unit (`ufw.service active`) with an active firewall (`ufw status: inactive`).
   - Check Docker's `DOCKER-USER` / `DOCKER-FORWARD` chains, because published Docker ports on wildcard interfaces bypass UFW's `INPUT` chain.
   - Note egress and DNS posture (unrestricted outbound vs filtered egress, DNS resolver/filtering policy, unexpected `ip_forward` or `route_localnet` sysctls).
4. **Workload & container boundaries:** inspect every container's network mode, published ports, privileges, and mounts (`docker ps`, `docker inspect` for `HostConfig.NetworkMode`, `Privileged`, `Binds`, `PidMode`, and `NetworkSettings.Ports`), plus Kubernetes `LoadBalancer`, `NodePort`, `ExternalIP`, or `Ingress` resources.
   - Flag wildcard host-port publications, `network_mode: host`, `pid: host`, `--privileged`, and mounted Docker sockets.
   - Distinguish VM boundaries (e.g., KVM separating DB, app, and service workloads) from shared-kernel containers. Availability settings such as Docker Live Restore are not security boundaries.
5. **Tunnels, proxies, and overlay meshes:** check `tailscale status`, `tailscale serve status --json`, `tailscale funnel status`, and `tailscale debug prefs` (`RunSSH`, `AdvertiseRoutes`, `ShieldsUp`, `AllowFunnel`). Confirm whether Tailscale Funnel is actually enabled on any port (do not misread `tailscale funnel status` echoing tailnet-only Serve entries as public Funnel — verify `"AllowFunnel"` in JSON). Check running processes and user/system systemd units for reverse-tunnel daemons, port-forwarding proxies, web servers, or webhook relays (`autossh`, `socat`, `stunnel`, `caddy`, `nginx`, `traefik`, or third-party HTTP/TCP tunnel agents).
6. **Identity, SSH & accounts:** inspect effective SSH config (`sshd -T` and the sshd drop-in directory): `PermitRootLogin`, `PasswordAuthentication`, `KbdInteractiveAuthentication`, `PubkeyAuthentication`, `AuthenticationMethods`, `ListenAddress`, `AllowTcpForwarding`, `AllowAgentForwarding`, `GatewayPorts`, `ClientAliveInterval`, `ClientAliveCountMax`, `MaxAuthTries`, `LoginGraceTime`.
   - Check recent SSH auth logs (`journalctl -u ssh`) for active internet scanning or unexpected logins.
   - Inspect SSH key posture: count keys per interactive user, check whether keys are hardware-backed FIDO2 (`sk-ssh-ed25519` / `sk-ecdsa` with touch/PIN) vs software-only keys on disk, confirm root has no SSH keys, flag shared non-attributable accounts, and list local accounts with interactive login shells via `getent passwd`.
7. **Host protection, OS baseline & telemetry health:**
   - Check OS patching and unattended updates (`systemctl is-active unattended-upgrades`, pending security updates) and whether host EDR / behavioral detection or `auditd` is running independently of the network perimeter.
   - Check whether security logs (firewall, SSH/auth, privilege escalation, container, backup) are forwarded off-box to a central SIEM/log store rather than stored only locally where an attacker can erase them.
   - **Monitor the monitoring:** verify log forwarders, metrics agents, and EDR daemons are actually active and recently delivering events — flag stale or broken telemetry pipelines as findings.
8. **Backup & recovery separation (stateful hosts/services):**
   - Check whether backups live in a separate trust domain / dedicated host, use encrypted authenticated transport (such as mTLS), and separate upload/write credentials on the production host from delete or decryption authority (immutable storage / Object Lock, client-side encryption for secret configs).
   - Check whether a restore has actually been tested; an untested backup is `Unverified`, not `Operational`.

### Code / PR / service surface (when reviewing software)

Inspect the diff or codebase across focused security lenses (fan out read-only subagents for large scopes per **swarm** or **self-review**):

- **Authn / Authz & tenancy:** missing auth checks, broken object-level authorization (IDOR), privilege escalation, hardcoded dev-auth flags left on outside localhost, weak token verification or non-constant-time secret comparison, implicit trust of network/proxy headers.
- **Untrusted input & injection:** SQL, shell/command execution (`shell=True`, unquoted interpolation), SSRF, path traversal (`..` / symlink escapes), XSS, template/prompt injection, deserialization, unvalidated external/RPC responses.
- **Secrets & data leaks:** credentials, tokens, private keys, `.env` files, or PII committed to git, logged to stdout/stderr, embedded in client bundles, or exposed via error messages/debug endpoints.
- **Crypto & transport:** plaintext sensitive traffic, disabled TLS verification, weak/static keys or nonces, predictable tokens.
- **Dependencies, build & supply chain:** unpinned download-and-execute commands, untrusted scripts, over-broad CI permissions, fork PR privilege escalation.

## Phase 3: Deep-dive checks & evidence

Apply **principle-prove-it-works** and **blast-radius** discipline:

1. **No speculative filler.** Every reported risk names the exact asset (`host:port`, `file:line`, config key, or container), the real precondition, and what an attacker on the untrusted side of the boundary can actually reach.
2. **Label verification status honestly.** Classify every reviewed control explicitly:
   - `Verified` — confirmed by live command output, packet/socket state, or test run.
   - `Partial` — enforced only on a subset of interfaces, hosts, or paths.
   - `Unverified` — reported in docs/configs or depends on external/per-site state not inspected here (never extrapolate one host's state to an entire fleet or multiple sites).
   - `Missing / Exposed` — absent or actively reachable across an untrusted boundary.
3. **Separate confirmed exposure from defense-in-depth gaps.** Example:
   - *Active exposure:* UFW inactive with `INPUT ACCEPT` while `sshd` listens on all interfaces (port 22) on a public IP (confirmed by live internet preauth hits in `journalctl -u ssh`).
   - *Cleared:* Tailscale Serve endpoints bound strictly to `tailscale0` with no `AllowFunnel` entries, and all Docker published ports bound to `127.0.0.1`.
   - *Defense-in-depth:* software-only SSH keys instead of hardware-backed FIDO2 (`ED25519-SK`), local-only logs with no off-box SIEM forwarding, untested backup restores, or stale Tailscale Serve routes.
4. **Never leak secrets into output.** Redact keys, tokens, session cookies, and private user data when quoting configs or logs.
5. **Never expose anything publicly while testing.** Warn the user explicitly before opening any port, tunnel, Funnel, webhook, or public deployment.

## Phase 4: Report, control matrix & remediation plan

Deliver a concise, scannable security report structured in this order:

1. **Verdict (1–2 lines):** is anything exposed to the open web / untrusted boundary right now, and is there any single-point-of-compromise gap?
2. **Confirmed exposures / findings (highest severity first):** severity (`Critical` / `High` / `Medium` / `Low`), exact asset/evidence, blast radius, and concrete fix.
3. **Control status matrix:** compact table covering perimeter/firewall, network segmentation, identity/SSH, workload isolation, host protection/patching, telemetry & SIEM health, and backup/recovery — each tagged `Verified`, `Partial`, `Unverified`, or `Missing / Exposed`.
4. **Verified safe / cleared surface:** what was checked and confirmed isolated.
5. **Hardening / follow-up recommendations:** ranked by leverage, clearly separated from urgent blockers. If this is a bare-metal host needing firewall/SSH lockdown, point to **`/lockdown-baremetal`** to apply and verify the hardening safely.
