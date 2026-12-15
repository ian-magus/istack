---
name: backup-and-restore-drill
description: "Audit, harden, and run a live isolated restore drill for databases and sensitive configuration backups: separate backup trust domain, mTLS transport, client-side encryption, immutable storage, split write/delete authority, and measured RPO/RTO proof. Use for /backup-and-restore-drill, 'test backups', or 'audit recovery'."
disable-model-invocation: true
---

# Backup and restore drill

Turn backups from "configured" into **proven recoverable**, and verify that a compromised production host cannot wipe or silently corrupt its own recovery history.

**Cardinal rules:**
1. **Never restore over production.** Every drill runs in a disposable, isolated environment (scratch host, isolated container, or temporary data directory) with outbound production hooks disabled.
2. **An untested backup is `Unverified`, not `Operational`.** Do not mark recovery working until a real restore starts cleanly and passes data-integrity checks.

Open a checklist with one entry per phase before starting:

1. Scope, RPO/RTO & threat scenarios
2. Backup architecture & authority-split audit
3. Isolated restore drill
4. Integrity verification & RPO/RTO measurement
5. Cleanup, monitoring & report

## Phase 1: Scope, RPO/RTO & threat scenarios

Define what is being audited or drilled:

1. **Assets in scope:** databases (e.g., PostgreSQL with full backups + continuous WAL archiving), stateful volumes, and sensitive configuration files containing credentials or keys.
2. **Target objectives:** record the required RPO (maximum acceptable data loss window) and RTO (maximum acceptable recovery time) — or note when none are formally set yet.
3. **Failure scenarios:** host hardware loss, accidental table/data deletion (requiring point-in-time recovery), compromised production host attempting to erase backups, and loss of primary decryption/access credentials.

## Phase 2: Backup architecture & authority-split audit

Inspect the live backup configuration rather than trusting docs:

### Database backups (e.g., PostgreSQL + `pgBackRest`)

1. **Separate trust domain:** backups land on a dedicated backup host or isolated storage account, not solely on the production disk.
2. **Authenticated encrypted transport:** verify TLS / mutual TLS (mTLS) between the database host and backup repository (check certificate validity and expiry).
3. **Continuous PITR capability:** confirm both scheduled full/differential/incremental backups and continuous WAL archiving are completing without backlog or errors (`pgbackrest info` or equivalent).
4. **Retention & off-site copies:** verify retention windows match business/compliance needs and whether an off-site copy exists outside the primary facility/region.

### Sensitive configuration & secret backups

Verify these safeguards before treating config backups as safe:

1. **Client-side encryption before upload:** plaintext secrets never reach object storage; encryption happens before upload (e.g., `age`, SOPS, or GPG).
2. **Split storage & decryption authority:** the production host holds narrowly scoped **write/append-only** upload credentials and cannot delete historical versions or decrypt archived recovery bundles.
3. **Immutable storage:** verify object versioning + immutability (e.g., S3 Object Lock) prevents retroactive deletion or overwrite within the retention window.
4. **Offline hardware-backed recovery keys & signed manifests:** confirm recovery keys are stored offline (e.g., hardware-backed or split custody) and backup manifests are integrity-checked/signed.

## Phase 3: Isolated restore drill

Execute a real restore against an isolated target (skip only if the user explicitly requested a read-only audit, and label recovery `Unverified` in the output):

### Database PITR drill

1. Provision an isolated scratch directory, container, or staging host with zero network routes to production consumers (disable webhooks, cron jobs, replication slots, and outbound app workers).
2. Record the start timestamp and pick a concrete recovery target (latest consistent point or a specific PITR timestamp/LSN).
3. Run the actual restore command from the backup repository (e.g., `pgbackrest --stanza=<name> --type=time --target="<timestamp>" restore` or equivalent) and start the database engine in isolated mode.
4. Capture any missing dependency, broken credential, slow transfer, or WAL replay error verbatim — those are the exact failures a real outage would hit.

### Encrypted configuration drill (when applicable)

1. Fetch one archived encrypted snapshot into a temporary `0700` directory.
2. Verify manifest signature/checksum, then run the documented offline recovery decryption step.
3. Confirm restored config files parse cleanly and match expected structure (never print secret values to stdout or chat).

## Phase 4: Integrity verification & RPO/RTO measurement

Prove the restored state is usable, not just that the process exited 0:

1. Run read-only integrity queries on the restored database: schema presence, key table row counts, latest committed transaction timestamp, and representative domain invariants.
2. Compare measured metrics against targets:
   - **Measured RPO:** gap between production's latest commit (or target timestamp) and the recovered database's latest committed transaction.
   - **Measured RTO:** wall-clock time from restore start to verified query readiness.
3. Verify backup failure alerting: confirm a failed backup or stalled WAL archive actually triggers an alert in monitoring/SIEM.

## Phase 5: Cleanup & handoff

1. Shut down the disposable restored instance and securely remove all temporary restored data and decrypted config files; confirm zero scratch artifacts remain.
2. Log any runbook drift discovered during the drill and propose concrete fixes.

## Output

- **Recovery verdict:** `Verified (Restore Tested)` / `Partial` / `Configured-Untested` / `Gap`.
- **Architecture & authority-split table:** separate host/domain, mTLS/transport encryption, PITR/WAL health, immutability, client-side encryption, write-vs-delete/decrypt separation, off-site copy, and failure alerting.
- **Drill scorecard:** backup ID/timestamp, target vs recovered timestamp (measured RPO), elapsed restore time (measured RTO), integrity check results, and cleanup confirmation.
- **Ranked fixes:** highest-leverage gaps first (authority split, immutability, broken alerting, missing off-site copies, runbook drift).
