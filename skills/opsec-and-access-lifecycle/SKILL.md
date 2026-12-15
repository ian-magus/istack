---
name: opsec-and-access-lifecycle
description: "Establish and audit operational security and human access governance: external identity compartmentalization, individual attributable admin accounts, hardware-token onboarding/offboarding and revocation checklists, and remote/home workstation perimeter hygiene. Use for /opsec-and-access-lifecycle, 'audit opsec', or 'access lifecycle checklist'."
disable-model-invocation: true
---

# OPSEC and access lifecycle

Reduce human-layer attack surface — OSINT, targeted phishing, credential sprawl, stale offboarded access, and flat home networks — while preserving clear internal accountability.

**Core principle:** external privacy reduces targeting; internal attribution, least privilege, and tested revocation enforce accountability. Neither substitutes for the other.

Open a checklist with one entry per phase before starting:

1. External identity compartmentalization (OPSEC)
2. Internal accounts & access lifecycle
3. Workstation & remote/home perimeter hygiene
4. Contractor & organizational controls
5. Gap summary & checklists

## Phase 1: External identity compartmentalization (OPSEC)

Audit where operators and engineers are exposed publicly (especially relevant for crypto, node/validator, security, or high-value infrastructure teams):

1. **Public vs privileged identity separation:** verify external communication channels (public chat, forums, social handles, public GitHub/git commit emails, domain registration) do not needlessly expose personal identities, home locations, or internal admin usernames.
2. **Pseudonym policy (where adopted):** separate external aliases from internal, attributable administrative identities and access registers. Confirm pseudonymity never obscures who holds privileged access internally or conflicts with legal/compliance identity obligations.
3. **Credential & email hygiene:** ensure privileged admin accounts use dedicated organization-managed emails/identities, never personal emails reused across public sites, and check for leaked/reused contact metadata in public repos.

## Phase 2: Internal accounts & access lifecycle

Audit human access across every privileged system (SSH/hosts, Tailscale/VPN, GitHub/Git, cloud/DNS/registrars, CI/CD, databases, secret managers):

1. **Individual attributable accounts & least privilege:** flag any shared root/admin accounts, shared SSH keys, or wildcard team-owner roles. Every operator gets an individual identity scoped strictly to their job.
2. **Onboarding checklist:**
   - Issue individual account + **primary and offline recovery** hardware tokens (`hardware-identity-setup`).
   - Grant minimum role-based access (no standing prod/DB write access unless required).
   - Record token serials/fingerprints, role grants, and owner in a single access register.
3. **Periodic access review:** set a recurring cadence (quarterly for prod/infra) to prune unused keys, inactive VPN/tailnet nodes, stale personal access tokens, and elevated permissions.
4. **Offboarding & emergency revocation checklist (must be testable):**
   - Ordered single-checklist runbook covering identity provider/SSO, VPN/tailnet device removal, SSH key/KRL revocation, GitHub/CI org membership, cloud/DNS/registrar roles, database users, and rotation of any shared secrets the departed person could read.
   - Verify a target revocation SLA (e.g., <1 hour for urgent offboarding) and verify revocation actually blocks access rather than leaving cached sessions open.

## Phase 3: Workstation & remote/home perimeter hygiene

Remote engineers' home networks are an active attack surface, not a trusted extension of production:

1. **Workstation baseline:** full-disk encryption enabled, short idle screen-lock timeout, automatic OS/browser security updates, endpoint protection/EDR where required, hardware-backed auth for password manager/SSO/SSH/VPN, and no long-lived plaintext production secrets sitting on disk.
2. **Home / remote network perimeter (for high-sensitivity roles):**
   - Prefer a managed stateful firewall appliance (e.g., dedicated pfSense/OPNsense or enterprise router) over default consumer ISP routers.
   - Segment work devices onto a separate VLAN/subnet isolated from household and IoT devices to limit lateral movement.
   - Enable DNS filtering (e.g., DNSBL) and inline intrusion detection/prevention where supported.
   - Forward only proportionate, work-related security telemetry (respecting household privacy boundaries).
3. **Independent trust enforcement:** confirm remote/home network protections are treated strictly as defense-in-depth — production access still requires independent hardware-backed VPN/SSH authentication and server-side authorization.
4. **Honest per-site tracking:** track home/workstation posture per person/site (`Verified` / `Partial` / `Unverified`); never claim uniform residential coverage without confirming each site.

## Phase 4: Organizational & contractor controls

Pair technical controls with clear human obligations:

1. **Confidentiality & authorized use:** ensure staff and contractor agreements cover confidentiality, acceptable use of privileged systems, explicit notice of security monitoring on work infrastructure, and incident-reporting duties (including lost/stolen hardware tokens or suspected phishing).
2. **Device & data offboarding:** define secure return or verified destruction of work laptops, hardware tokens, local repo clones, and sensitive files upon departure.
3. **Escalation & break-glass rules:** document who can authorize emergency access or recovery-token use, how break-glass actions are logged, and mandatory post-use credential rotation.

## Output

- **OPSEC & identity-separation findings:** public-exposure leaks, shared accounts, or attribution gaps.
- **Access lifecycle readiness:** status (`Verified` / `Documented-Untested` / `Gap`) for onboarding, periodic review, and offboarding/revocation across every system in scope.
- **Workstation & remote-perimeter table:** per-control coverage tagged `Verified`, `Partial`, or `Unverified`.
- **Actionable checklists:** concrete onboarding/offboarding revocation list and ranked next steps.
