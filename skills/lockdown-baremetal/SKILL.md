---
name: lockdown-baremetal
description: "Harden and lock down a bare-metal Linux dev box or server safely without locking yourself out: deny-by-default firewall (UFW/nftables), Tailscale-only ingress, SSH hardening, Docker loopback isolation, and live verification. Use for /lockdown-baremetal, 'lock down this box', or 'harden firewall and SSH'."
disable-model-invocation: true
---

# Lock down bare-metal

Safely lock down a Linux bare-metal server or dev box so nothing is exposed to the public internet while preserving remote access (Tailscale and active SSH fallback) and local container/Kubernetes workflows.

**Cardinal rule: never lock the operator out.** Verify how the current session is connected, confirm the replacement access path (such as Tailscale) actually works *before* closing public SSH, and verify every rule live after applying.

Open a checklist with one entry per phase before making changes:

1. Pre-flight & access audit
2. Confirm lockdown plan
3. Apply firewall (default-deny inbound)
4. Harden SSH & host defaults
5. Audit Docker, tunnels & services
6. Live verification & persistence check

## Phase 1: Pre-flight & access audit (read-only)

Inspect the host before touching any rule:

1. **Current SSH session:** run `ss -tnp '( sport = :22 )'` and check `journalctl -u ssh` for recent accepted logins. Note the exact local IP (`8.x.x.x` public vs `100.x.y.z` tailnet) and client source IP of the active session.
2. **Interfaces & routes:** run `ip -br a` and `ip r`. Identify the public interface, private/LAN interface, `tailscale0`, and Docker/CNI bridges.
3. **Tailscale health (if used):** run `tailscale status`, `tailscale ip`, and test reachability to the operator's active peer(s) with `tailscale ping -c 1 --timeout 3s <peer-ip>`. Check `tailscale serve status --json` to confirm no unintended `AllowFunnel` public exposures exist.
4. **Current firewall & backend:** check `ufw status verbose`, `ufw show added`, `/etc/ufw/ufw.conf`, `/etc/default/ufw`, `iptables -S INPUT`, `iptables -S FORWARD`, `ip6tables -S INPUT`, and `update-alternatives --display iptables`. Note any existing provisioning rules (for example, an internal management/bastion IP) and note whether Docker or Tailscale has chains in `INPUT`/`FORWARD`.
5. **Effective SSH config:** inspect `sshd -T` and `/etc/ssh/sshd_config.d/*`. Check if config files carry an Ansible/Terraform/cloud-init header warning that manual edits may be overwritten on re-convergence — flag that to the operator so changes also go back into IaC.
6. **Listening sockets & Docker ports:** inspect `ss -tulnwp` and `docker ps` / `docker inspect` for any non-loopback host listeners or `0.0.0.0:<port>` Docker publications (which bypass UFW `INPUT`).

## Phase 2: Confirm lockdown plan

Before changing firewall or SSH rules, present the exact changes and confirm any high-impact choice:

- **Default firewall posture:** `default deny incoming`, `default allow outgoing`, `default deny routed` (preserving Docker/Tailscale `FORWARD` chains).
- **Allowed inbound rules:**
  - Allow all inbound on `tailscale0` (`ufw allow in on tailscale0`).
  - Allow Tailscale WireGuard UDP port `41641/udp` (for direct encrypted peer-to-peer tunnels; optional if DERP-only is preferred — note it does not expose any app or shell).
  - Preserve explicit management/provisioning IPs if needed (ask if uncertain).
  - **Lockout protection:** if the active SSH session arrived over the public IP, keep a temporary allow rule scoped strictly to the current client IP (`ufw allow from <client-ip> to any port 22 proto tcp`) until the operator confirms SSH over Tailscale works, *then* remove that public-IP rule in a second step. Never drop the active public SSH IP without confirming a working tailnet SSH login first.
- **Public exposure warning:** if any requested rule, Funnel, tunnel, or wildcard bind would expose a service to the public internet, stop and warn the user explicitly before proceeding.

## Phase 3: Apply firewall (default-deny inbound)

Apply rules atomically in one sequence so allow rules exist *before* enabling default-deny:

1. Set defaults:
   - `ufw default deny incoming`
   - `ufw default allow outgoing`
2. Add allow rules *before* enabling:
   - `ufw allow in on tailscale0 comment "Allow all traffic on Tailscale interface"`
   - `ufw allow 41641/udp comment "Tailscale WireGuard direct"` (if direct P2P desired)
   - Temporary fallback if currently connected via public IP: `ufw allow from <current-client-ip> to any port 22 proto tcp comment "Temporary SSH client IP fallback"`
3. Enable firewall: `ufw --force enable` (and confirm `ENABLED=yes` in `/etc/ufw/ufw.conf` and `systemctl is-enabled ufw` returns `enabled`).
4. Verify kernel state immediately:
   - `ufw status verbose` shows `Status: active` and `Default: deny (incoming)`.
   - `iptables -S INPUT` and `ip6tables -S INPUT` both show `-P INPUT DROP`.
   - `iptables -S FORWARD` still preserves `ts-forward`, `DOCKER-USER`, and `DOCKER-FORWARD` so containers and Tailscale keep working.
   - Verify outbound connectivity, Tailscale ping, Docker container health, and the active SSH session remain intact.

## Phase 4: Harden SSH & host defaults

Check each item against live state and fix gaps (prefer a drop-in under `/etc/ssh/sshd_config.d/` rather than editing the distro default file; always validate with `sshd -t` before reloading):

1. **Key-only auth, no root login:**
   - `PermitRootLogin no`
   - `PasswordAuthentication no`
   - `KbdInteractiveAuthentication no`
   - `PubkeyAuthentication yes`
   - `AuthenticationMethods publickey`
   - `MaxAuthTries 3`, `LoginGraceTime 30`
2. **Restrict SSH listener (optional, after tailnet SSH is confirmed):** once the operator confirms they can SSH via Tailscale (and does not need public/LAN SSH), either remove the temporary public-IP UFW rule, or bind `ListenAddress <tailscale-ipv4>` / `<tailscale-ipv6>` in sshd config (note: if `sshd` starts before `tailscale0` is up on boot, prefer keeping UFW blocking public port 22 over hard-binding `ListenAddress` to `tailscale0`, unless systemd ordering `After=tailscaled.service` + `ip_nonlocal_bind` is configured and tested).
3. **Accounts & SSH keys:** verify the root account has no SSH login keys configured, only expected user keys exist in each login user's SSH authorized keys file, and no unexpected interactive accounts appear in `getent passwd`.
4. **Automatic security updates:** confirm `unattended-upgrades` is installed and active (`systemctl is-active unattended-upgrades`).
5. **IaC drift check:** if `/etc/ssh/sshd_config.d/*` or UFW rules are managed by Ansible/cloud-init, warn the operator so the hardening is mirrored in provisioning playbooks and won't be reverted on the next run.

## Phase 5: Audit Docker, tunnels & services

UFW's `INPUT` chain does **not** block Docker containers published on `0.0.0.0:<port>` because Docker inserts `DNAT` and `FORWARD` rules directly.

1. Check every container with `docker ps` and `docker inspect`. Any container publishing a host port without `127.0.0.1:` (or the Tailscale IP) is reachable from the public internet unless blocked in `DOCKER-USER`.
   - Fix at the source: rebind compose/container ports to `127.0.0.1:<host_port>:<container_port>`.
   - Optionally add `DOCKER-USER` drop rules for non-tailnet public interfaces when Docker hosts untrusted/dynamic bindings.
2. Check `tailscale serve status --json` and `tailscale funnel status`: remove any stale or unintended `AllowFunnel` public routes, and list stale tailnet-only Serve routes for cleanup.
3. Check for forgotten reverse-tunnel agents, port-forwarding proxies, or public webhooks (`autossh`, `socat`, `stunnel`, or third-party HTTP/TCP tunnel clients) and stop any that should not be running.
4. Confirm `net.ipv4.conf.all.route_localnet = 0` so external packets cannot route to `127.0.0.1` listeners.

## Phase 6: Live verification & handoff

Prove the end state from real tool output (per **principle-prove-it-works**):

1. `ufw status verbose` — active, default deny incoming, minimal explicit allow list.
2. `iptables -S INPUT` & `ip6tables -S INPUT` — `-P INPUT DROP`.
3. `ss -tulnwp` — confirm no unexpected public/wildcard listeners exist outside intentionally firewalled ports.
4. `tailscale serve status --json` — zero unexpected `AllowFunnel` entries; `tailscale ping` healthy.
5. Docker / k3d / local services still healthy and bound to `127.0.0.1`.
6. Give the operator the exact one-line follow-up command to remove any temporary public-IP SSH fallback rule once they test SSH over Tailscale (e.g., `ssh ubuntu@<tailscale-ip>` then delete the temporary UFW rule `ufw delete allow from <client-ip> to any port 22 proto tcp` with elevated privileges).

## Output

- **Before → After posture:** what was open before vs enforced now.
- **Active firewall rules:** exact `ufw status verbose` summary and verified `INPUT DROP` state.
- **Verified still working:** active SSH session, Tailscale reachability, Docker/local services.
- **Remaining follow-ups:** temporary fallback rule removal command (after tailnet SSH test), any IaC/Ansible sync notes, or stale services/routes to prune.
