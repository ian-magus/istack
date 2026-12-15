---
name: security-architecture-review
description: "Run a defense-in-depth trust-domain security architecture review: separate workstation, public-facing, critical workload, and backup domains; run assume-breach blast-radius scenarios; produce an honest control status inventory and dependency-ordered rollout plan. Use for /security-architecture-review, 'review security architecture', or 'map trust domains'."
disable-model-invocation: true
---

# Security architecture review

Evaluate or design an infrastructure/system security architecture from first principles around one invariant: **no single compromised system or credential should grant unrestricted access to the rest of the environment.**

Copy control objectives and validation rigor — never blindly copy another organization's vendor stack or topology. Size every control to the actual assets, team, and threat model.

Open a checklist with one entry per phase before starting:

1. Scope, crown jewels & threat model
2. Trust-domain & boundary mapping
3. Assume-breach blast-radius walkthrough
4. Honest control status inventory
5. Dependency-ordered rollout roadmap

## Phase 1: Scope, crown jewels & threat model

Ground the review in reality before drawing boxes:

1. **Crown jewels:** name the assets whose compromise would be existential or severe (signing/treasury keys, production databases, customer funds/PII, deploy/CI secrets, admin access to bare-metal/cloud).
2. **Threat scenarios:** rank the realistic attackers for this team (opportunistic internet scanners, compromised employee laptop or home network, compromised public-facing service or peer/RPC node, malicious upstream API/oracle/RPC data, supply-chain/dependency compromise, targeted phishing/social engineering).
3. **Evidence boundary:** distinguish what is verified in live infra/IaC from what is owner-reported or planned. Never present a slide deck or aspirational doc as an independent audit.

## Phase 2: Trust-domain & boundary mapping

Map systems into explicit, separate trust domains and verify what enforces every crossing:

1. **Recommended domain separation:**
   - **Workstation / residential work networks:** employee devices and remote/home perimeters.
   - **Public-facing / untrusted-peer infrastructure:** web frontends, public APIs, blockchain peer sync / RPC nodes, external webhooks.
   - **Critical production workloads & data:** core services, databases, signing/validator/oracle workloads, secret stores.
   - **Backup & recovery infrastructure:** separate host/account/storage domain for database WAL/snapshots and encrypted secret-config backups.
   - **Security operations & telemetry:** centralized SIEM, alert triage, and audit logs.
2. **Check three architecture invariants at every boundary:**
   - **Independent trust enforcement:** being on a protected home network, corporate LAN, or VPN does not implicitly authorize production access — every sensitive boundary requires its own authenticated identity and authorization policy.
   - **Separation is not data integrity:** isolating a public RPC, third-party API, or ingress tier reduces network blast radius, but that upstream can still return forged, stale, or malicious payloads. Verify validation, quorum/signing, or sanity checks at the consumer.
   - **Real isolation boundaries vs availability features:** distinguish hypervisor/VM boundaries (e.g., KVM separating DB, app, and service VMs) from shared-kernel containers, and never count availability settings (like Docker Live Restore or HA failover) as security isolation.

## Phase 3: Assume-breach blast-radius walkthrough

Walk four concrete compromise scenarios against the current (or proposed) design and record what stops lateral movement — or where nothing does:

1. **Compromised employee workstation or home network:** can the attacker reach production without a physical hardware token? Can they pivot from household/IoT devices to work devices?
2. **Compromised public-facing app, container, or RPC node:** what internal networks, metadata endpoints, secrets, or databases are reachable from that host? Is egress controlled?
3. **Stolen config file or static credential:** which credentials are reusable without physical token presence? Can stolen production credentials delete or decrypt backups?
4. **Destructive incident (ransomware, bad migration, rogue admin):** are backups isolated, immutable, and restore-tested? Can logs prove what happened after the fact?

## Phase 4: Honest control status inventory

Build a single status table across the seven defense-in-depth layers. Tag every control strictly as one of:

- `Verified` — confirmed by live inspection, test, or drill.
- `Operational (Owner-Reported)` — reported running, not independently verified in this review.
- `In Progress` — partially deployed or mid-migration (name what is still pending).
- `Planned` — designed or proposed, not deployed.
- `Gap` — missing and needed for the threat model.

Cover all seven layers:
1. Scope, threat model & external OPSEC
2. Trust-domain separation & workload isolation
3. Layered network perimeter, segmentation, IPS/DNS & remote access
4. Hardware-backed identity (SSH, VPN, recovery tokens, revocation)
5. Standardized OS baseline, patching, host EDR & centralized SIEM telemetry
6. Alert triage, investigation playbooks & human-approval governance
7. Isolated mTLS backups, encrypted immutable secret-config backups & tested restore drills

## Phase 5: Dependency-ordered rollout roadmap

Sequence recommendations in dependency order so later controls build on solid foundations:

1. **Scope & OPSEC** — define critical workloads, threat model, and internal vs external identity separation.
2. **Trust domains** — separate workstation, public-facing, critical production, database, and backup networks/hosts.
3. **Perimeter & segmentation** — enforce default-deny firewalls, VLAN/subnet isolation, and appropriate IPS/DNS/egress controls.
4. **Hardware-backed identity** — roll out primary + recovery tokens for SSH/VPN (`hardware-identity-setup`).
5. **Host protection & telemetry** — standardize OS baselines/patching, host EDR/auditd, and off-box SIEM with silent-source checks (`lockdown-baremetal`, `security-telemetry-setup`).
6. **Alert triage & response** — operationalize investigation playbooks, escalation, and human-approval gates.
7. **Tested recovery & governance** — deploy isolated backups, immutable encrypted config recovery, and recurring restore drills (`backup-and-restore-drill`, `opsec-and-access-lifecycle`).

## Output

- **Architecture summary & core gaps:** top 3–5 highest-leverage architectural risks.
- **Trust-domain diagram (plain text or Mermaid):** domains, crossing paths, and enforcement gates.
- **Assume-breach blast-radius table:** scenario, current containment, and worst-case reach.
- **Control status inventory:** honest table across all 7 layers with explicit status tags.
- **Sequenced roadmap:** next concrete milestones sized to the team, linking directly to `/security-review`, `/lockdown-baremetal`, `/hardware-identity-setup`, `/security-telemetry-setup`, `/backup-and-restore-drill`, and `/opsec-and-access-lifecycle`.
