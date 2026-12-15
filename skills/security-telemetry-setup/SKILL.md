---
name: security-telemetry-setup
description: "Design, audit, and verify security observability, off-box log forwarding (syslog-ng/SIEM), alert triage workflows, and telemetry-health / silent-source monitoring. Use for /security-telemetry-setup, 'audit security logs', or 'set up SIEM and alert triage'."
disable-model-invocation: true
---

# Security telemetry setup

Ensure security-relevant events leave the host reliably into centralized monitoring, alerts follow a repeatable triage workflow with human approval for disruptive actions, and **the monitoring stack itself is monitored** so silent failures surface quickly.

**Cardinal rule:** never mark a log source `Operational` from config files alone — prove a real event arrived in the central store and verify silent-source detection exists.

Open a checklist with one entry per phase before starting:

1. Source inventory & blind-spot map
2. Off-box log forwarding & transport hygiene
3. Priority detections & alert triage workflow
4. Telemetry health (monitor the monitoring)
5. End-to-end delivery proof & report

## Phase 1: Source inventory & blind-spot map

Map every security telemetry domain and verify live where each currently lands (off-box SIEM, local-only disk, or absent):

- **Network & perimeter:** firewall drops/allows, inline IPS alerts, DNS filtering blocks, VPN auth & session logs.
- **Identity & access:** SSH auth successes/failures, invalid users, key changes, privilege escalation, account/group modifications.
- **Host & endpoint:** EDR/behavioral detections, `auditd` security events, unexpected service/unit changes, kernel/security updates.
- **Workloads & data:** container start/stop/exec/privilege events, application auth failures, database admin/schema events, backup & WAL archiving failures.

For distributed or residential setups (home firewalls, remote laptops), verify coverage **per site/host** and keep privacy boundaries proportionate (collect work-related security telemetry, not unrelated household traffic). Never extrapolate one checked host to an entire fleet.

## Phase 2: Off-box log forwarding & transport hygiene

Local-only logs are easy for an attacker with host access to truncate or disable:

1. Verify a dedicated forwarder (`syslog-ng`, `rsyslog`, OpenTelemetry/Vector/Fluent Bit, or SIEM collector) sends priority logs off-box to the centralized SIEM (e.g., RunReveal or equivalent).
2. Verify transport security: encrypted TLS (prefer mutual TLS or scoped ingest tokens), disk-backed retry buffers for transient network outages, and certificate/token expiry tracking.
3. Verify log hygiene: structured timestamps (UTC, NTP-synced), consistent host/environment tags, and redaction of secrets, auth headers, and sensitive payloads before shipping.
4. Warn explicitly before enabling any public ingest endpoint or webhook URL.

## Phase 3: Priority detections & alert triage workflow

Pair detection with repeatable investigation rather than dumping raw alerts into chat:

1. **High-signal starter detections:**
   - Repeated auth failures or unexpected successful SSH/VPN logins (especially from new geographies/ASNs or non-hardware keys).
   - Firewall/IPS spikes, unexpected outbound connections from sensitive subnets, or newly opened listening ports.
   - Privilege escalation, new local accounts/SSH keys, disabled security/EDR/firewall services, or container privilege escalation.
   - Backup job failures, WAL archiving stalls, or object-storage policy/deletion attempts.
2. **Triage & investigation pipeline (e.g., SIEM → Tracecat or equivalent):**
   - Route alerts into an automated initial-enrichment pass (correlate host, user, recent deploys, prior alerts, IP reputation) that produces a concise evidence bundle.
   - Define severity tiers, escalation path, evidence retention, and disposition states (`true-positive`, `benign-expected`, `false-positive-tune`).
   - **Human approval gate:** automated workflows may enrich, ticket, and notify; any disruptive action (isolating a production host, revoking operator tokens, blocking production traffic) requires explicit human authorization unless pre-approved under a documented emergency runbook.

## Phase 4: Telemetry health (monitor the monitoring)

A silent log pipeline is worse than none because it creates false confidence:

1. Define an expected heartbeat or event cadence per onboarded source (per host, firewall, EDR, VPN, and backup job).
2. Configure freshness / silent-source alerts that fire when a source stops reporting, queue backlogs grow, or forwarder error rates spike.
3. Verify the alerting channel itself has an independent health check or dead-man's switch.

## Phase 5: End-to-end delivery proof

Prove every claimed pipeline with live evidence (per **principle-prove-it-works**):

1. Check forwarder daemon health and recent delivery stats (`systemctl is-active`, error logs, queue depth).
2. Emit one benign, uniquely tagged test event (e.g., `logger -t istack-telemetry-probe "probe-<id>"`) or locate a fresh real event on the host, then query the centralized SIEM to confirm it landed with the right host tag and timestamp.
3. Verify at least one alert-triage route fires end to end on a non-disruptive test trigger, and confirm silent-source dashboards reflect current live timestamps.

## Output

- **Telemetry source matrix:** table of source, host/site scope, off-box destination, transport security, silent-source alert (`Yes`/`No`), and status (`Verified` / `Partial` / `Local-only` / `Unverified` / `Missing`).
- **End-to-end proof:** exact test event or live event ID observed in the SIEM and triage tool.
- **Detection & response summary:** active high-signal rules, triage workflow, and human-approval boundary.
- **Ranked gaps:** missing critical sources, local-only logs, unmonitored forwarders, or noisy rules to tune.
