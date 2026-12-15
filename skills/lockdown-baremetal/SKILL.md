---
name: lockdown-baremetal
description: "Harden and lock down a bare-metal Linux dev box or server safely without locking yourself out: deny-by-default firewall (UFW/nftables), Tailscale/VPN-only ingress, hardware-backed SSH hardening, container/workload isolation, telemetry & patch checks, and live verification. Use for /lockdown-baremetal, 'lock down this box', or 'harden firewall and SSH'."
disable-model-invocation: true
---

# Lock down bare-metal

Safely lock down a Linux bare-metal server or dev box so nothing is exposed to the public internet while preserving remote access (Tailscale/VPN and active SSH fallback) and local container/Kubernetes workflows.

**Cardinal rules:**
1. **Never lock the operator out.** Verify how the current session is connected, confirm the replacement access path (such as Tailscale or a secondary hardware token) works *before* closing public SSH or removing old keys, and verify every rule live after applying.
2. **No single point of compromise.** Keep management ingress, workload isolation, host logging, and backup credentials compartmentalized — network access alone must not bypass host authentication.

Open a checklist with one entry per phase before making changes:

1. Pre-flight & access audit
2. Confirm lockdown plan
3. Apply firewall (default-deny inbound & interface scoping)
4. Harden SSH, identity & OS baseline
5. Audit Docker, tunnels, egress & backup boundaries
6. Live verification & handoff

## Phase 1: Pre-flight & access audit (read-only)

Inspect the host before touching any rule:

1. **Current SSH session:** run `ss -tnp '( sport = :22 )'` and check `journalctl -u ssh` for recent accepted logins. Note the exact local IP (public vs tailnet/VPN) and client source IP of the active session.
2. **Interfaces & routes:** run `ip -br a` and `ip r`. Identify the public interface, any private/LAN interfaces, `tailscale0` / VPN interfaces, and Docker/CNI bridges.
3. **Tailscale / VPN health (if used):** run `tailscale status`, `tailscale ip`, and test reachability to the operator's active peer(s) with `tailscale ping -c 1 --timeout 3s <peer-ip>`. Check `tailscale serve status --json` to confirm no unintended `AllowFunnel` public exposures exist, and check `tailscale debug prefs` for `RunSSH`, `AdvertiseRoutes`, and `ShieldsUp`.
4. **Current firewall & backend:** check `ufw status verbose`, `ufw show added`, `/etc/ufw/ufw.conf`, `/etc/default/ufw`, `iptables -S INPUT`, `iptables -S FORWARD`, `ip6tables -S INPUT`, and `update-alternatives --display iptables`. Note any existing provisioning rules (for example, an internal management/bastion IP) and note whether Docker or Tailscale has chains in `INPUT`/`FORWARD`.
5. **Effective SSH config & key posture:** inspect `sshd -T` and `/etc/ssh/sshd_config.d/*`. Check whether authorized keys are hardware-backed FIDO2 (`sk-ssh-ed25519` / `sk-ecdsa`) or software-only keys on disk, and verify whether a tested recovery key/token exists before modifying auth. Check if config files carry an Ansible/Terraform/cloud-init header warning that manual edits may be overwritten on re-convergence — flag that to the operator so changes also go back into IaC.
6. **Listening sockets, containers & host services:** inspect `ss -tulnwp`, `docker ps` / `docker inspect` (published ports, `Privileged`, `NetworkMode`, mounts), `systemctl is-active unattended-upgrades`, and any running EDR/log-forwarding agents (`auditd`, `rsyslog`, `syslog-ng`, etc.).

## Phase 2: Confirm lockdown plan

Before changing firewall or SSH rules, present the exact changes and confirm any high-impact choice:

- **Default firewall posture:** `default deny incoming`, `default allow outgoing` (or scoped egress for high-assurance production nodes), `default deny routed` (preserving Docker/Tailscale `FORWARD` chains).
- **Allowed inbound rules:**
  - Allow inbound on `tailscale0` (`ufw allow in on tailscale0`) — or scope further to specific ports on `tailscale0` if the tailnet is shared across multiple users/roles.
  - Allow Tailscale WireGuard UDP port `41641/udp` (for direct encrypted peer-to-peer tunnels; optional if DERP-only is preferred — note it does not expose any app or shell).
  - Do **not** blindly allow all traffic on secondary private/LAN interfaces; allow only explicitly required management or cluster peers.
  - Preserve explicit management/provisioning IPs if needed (ask if uncertain).
  - **Lockout protection:** if the active SSH session arrived over the public IP, keep a temporary allow rule scoped strictly to the current client IP (`ufw allow from <client-ip> to any port 22 proto tcp`) until the operator confirms SSH over Tailscale/VPN works, *then* remove that public-IP rule in a second step. Never drop the active public SSH IP without confirming a working tailnet SSH login first.
- **Public exposure warning:** if any requested rule, Funnel, tunnel, or wildcard bind would expose a service to the public internet, stop and warn the user explicitly before proceeding.

## Phase 3: Apply firewall (default-deny inbound)

Apply rules atomically in one sequence so allow rules exist *before* enabling default-deny:

1. Set defaults:
   - `ufw default deny incoming`
   - `ufw default allow outgoing`
2. Add allow rules *before* enabling:
   - `ufw allow in on tailscale0 comment "Allow all traffic on Tailscale interface"` (or specific ports if the tailnet is multi-tenant)
   - `ufw allow 41641/udp comment "Tailscale WireGuard direct"` (if direct P2P desired)
   - Temporary fallback if currently connected via public IP: `ufw allow from <current-client-ip> to any port 22 proto tcp comment "Temporary SSH client IP fallback"`
3. Enable firewall: `ufw --force enable` (and confirm `ENABLED=yes` in `/etc/ufw/ufw.conf` and `systemctl is-enabled ufw` returns `enabled`).
4. Verify kernel state immediately:
   - `ufw status verbose` shows `Status: active` and `Default: deny (incoming)`.
   - `iptables -S INPUT` and `ip6tables -S INPUT` both show `-P INPUT DROP`.
   - `iptables -S FORWARD` still preserves `ts-forward`, `DOCKER-USER`, and `DOCKER-FORWARD` so containers and Tailscale keep working.
   - Verify outbound connectivity, Tailscale ping, Docker container health, and the active SSH session remain intact.

## Phase 4: Harden SSH, identity & OS baseline

Check each item against live state and fix gaps (prefer a drop-in under `/etc/ssh/sshd_config.d/` rather than editing the distro default file; always validate with `sshd -t` before reloading):

1. **Key-only auth, no root login, tight session defaults:**
   - `PermitRootLogin no`
   - `PasswordAuthentication no`
   - `KbdInteractiveAuthentication no`
   - `PubkeyAuthentication yes`
   - `AuthenticationMethods publickey`
   - `MaxAuthTries 3`, `LoginGraceTime 30`
   - `ClientAliveInterval 300`, `ClientAliveCountMax 2` (drop idle/dead sessions)
   - `X11Forwarding no`, `GatewayPorts no`, `PermitUserEnvironment no` (and `AllowAgentForwarding no` unless intentionally required)
2. **Hardware-backed SSH keys (recommended upgrade):**
   - Prefer FIDO2 hardware-backed keys (`sk-ssh-ed25519@openssh.com` / `ED25519-SK`, physical touch required; add `verify-required` for PIN enforcement on high-assurance hosts) over reusable software keys on disk.
   - Provision and test both a **primary** and an **offline recovery** hardware token before revoking software keys.
3. **Restrict SSH listener (optional, after tailnet SSH is confirmed):** once the operator confirms they can SSH via Tailscale (and does not need public/LAN SSH), either remove the temporary public-IP UFW rule, or bind `ListenAddress <tailscale-ipv4>` / `<tailscale-ipv6>` in sshd config (note: if `sshd` starts before `tailscale0` is up on boot, prefer keeping UFW blocking public port 22 over hard-binding `ListenAddress` to `tailscale0`, unless systemd ordering `After=tailscaled.service` + `ip_nonlocal_bind` is configured and tested).
4. **Accounts & least privilege:** verify the root account has no SSH login keys configured, only individual attributable user keys exist in each login user's SSH authorized keys file, no unexpected interactive accounts appear in `getent passwd`, and privileged admin permissions match the host's risk tier.
5. **OS baseline, patching & host telemetry:**
   - Confirm `unattended-upgrades` is installed and active (`systemctl is-active unattended-upgrades`) and OS baseline/packages are current.
   - Confirm kernel network hardening sysctls (`net.ipv4.conf.all.accept_redirects = 0`, `net.ipv4.conf.all.send_redirects = 0`, `net.ipv4.tcp_syncookies = 1`, `net.ipv4.conf.all.route_localnet = 0`).
   - Check whether host EDR (for production/sensitive estates), `auditd`, and off-box log forwarding (syslog-ng/SIEM) are active and healthy. Flag local-only logging as a gap for production or shared hosts.
6. **IaC drift check:** if `/etc/ssh/sshd_config.d/*` or UFW rules are managed by Ansible/Terraform/cloud-init, warn the operator so the hardening is mirrored in provisioning playbooks and won't be reverted on the next run.

## Phase 5: Audit Docker, tunnels, egress & backup boundaries

UFW's `INPUT` chain does **not** block Docker containers published on `0.0.0.0:<port>` because Docker inserts `DNAT` and `FORWARD` rules directly.

1. **Docker port & privilege isolation:** check every container with `docker ps` and `docker inspect`.
   - Any container publishing a host port without `127.0.0.1:` (or the Tailscale IP) is reachable from the public internet unless blocked in `DOCKER-USER`. Rebind ports to `127.0.0.1:<host_port>:<container_port>`, and add `DOCKER-USER` drop rules for non-tailnet public interfaces when Docker hosts dynamic bindings.
   - Flag `--privileged`, `network_mode: host`, `pid: host`, and containers mounting the host Docker socket. Separate untrusted/public-facing workloads from sensitive databases/key material at a VM boundary where practical (Docker Live Restore is for availability, not isolation).
2. **Tailscale & tunnels:** check `tailscale serve status --json` and `tailscale funnel status`: remove any stale or unintended `AllowFunnel` public routes, and list stale tailnet-only Serve routes for cleanup. Check for forgotten reverse-tunnel agents, port-forwarding proxies, or public webhooks (`autossh`, `socat`, `stunnel`, or third-party HTTP/TCP tunnel clients) and stop any that should not be running.
3. **Egress & DNS hygiene:** on production or high-sensitivity nodes, check whether outbound traffic and DNS are restricted/filtered (e.g. perimeter DNSBL / controlled egress) rather than wide-open internet egress.
4. **Backup & secret boundary check:** if the host runs backups, confirm backup destinations live on a separate host/domain over authenticated TLS (e.g. mTLS), upload credentials on this host cannot delete or overwrite historical backups, and secret configs are encrypted client-side before leaving the host.

## Phase 6: Live verification & handoff

Prove the end state from real tool output (per **principle-prove-it-works**) and clearly distinguish **Verified live** from **Recommended next**:

1. `ufw status verbose` — active, default deny incoming, minimal explicit allow list.
2. `iptables -S INPUT` & `ip6tables -S INPUT` — `-P INPUT DROP`.
3. `ss -tulnwp` — confirm no unexpected public/wildcard listeners exist outside intentionally firewalled ports.
4. `sshd -T` — key-only auth, no root login, timeouts enforced.
5. `tailscale serve status --json` — zero unexpected `AllowFunnel` entries; `tailscale ping` healthy.
6. Docker / k3d / local services still healthy and bound to `127.0.0.1`.
7. Give the operator the exact one-line follow-up command to remove any temporary public-IP SSH fallback rule once they test SSH over Tailscale (e.g., `ssh ubuntu@<tailscale-ip>` then delete the temporary UFW rule `ufw delete allow from <client-ip> to any port 22 proto tcp` with elevated privileges).

## Output

- **Before → After posture:** what was open before vs enforced now.
- **Active firewall rules:** exact `ufw status verbose` summary and verified `INPUT DROP` state.
- **Verified live:** active SSH session, Tailscale reachability, SSH/OS settings, Docker/local services.
- **Remaining follow-ups (Unverified / Next):** temporary fallback rule removal command (after tailnet SSH test), hardware-backed SSH key migration, off-box log forwarding / EDR, backup restore testing, any IaC/Ansible sync notes, or stale services/routes to prune.
