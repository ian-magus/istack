---
name: hardware-identity-setup
description: "Provision and migrate SSH and VPN access to hardware-backed identity (YubiKey FIDO2 ED25519-SK and PIV/X.509) with lockout-proof rollout: primary + offline recovery tokens, PIN/touch verification, parallel testing, and revocation checks. Use for /hardware-identity-setup, 'set up YubiKey SSH', or 'hardware-backed auth'."
disable-model-invocation: true
---

# Hardware identity setup

Migrate privileged SSH and VPN access from reusable software keys and static credentials to hardware-backed tokens (such as YubiKey FIDO2 `ED25519-SK` for SSH and PIV ECC P-256 client certificates for VPN) so private key material never leaves the physical token.

**Cardinal rule: never cut over without a tested recovery token.** Provision, enroll, and prove both a **primary** token and an **offline recovery** token before retiring any existing access path.

Open a checklist with one entry per phase before changing auth:

1. Compatibility & access inventory
2. Primary + recovery token enrollment
3. Parallel deployment & live login proof
4. Enforcement & legacy key retirement
5. Revocation drill & documentation

## Phase 1: Compatibility & access inventory (read-only)

Verify every link in the chain before enrolling or enforcing:

1. **Client & server versions:** confirm OpenSSH 8.2+ (and `libfido2` support) on both workstations and target hosts for FIDO2 SSH (`sk-ssh-ed25519@openssh.com`). For VPN PIV certificates, confirm the VPN client, OS smart-card middleware (PKCS#11 / CryptoTokenKit), and gateway CA validation chain all support ECC P-256 tokens.
2. **Existing access map:** list target hosts/groups, active SSH public keys per user, VPN profiles, bastion/tailnet paths, and whether SSH config is managed by Ansible, Terraform, or cloud-init (so enforcement changes also go into IaC).
3. **Token inventory:** confirm each operator has at least **two** hardware tokens (one daily primary, one labeled offline recovery token stored separately). Never enforce hardware-only access on a single token.

## Phase 2: Primary + recovery token enrollment

Keep token PINs, PUKs, management keys, and private key handles out of chat, logs, and git.

### SSH (FIDO2 `ED25519-SK`)

1. Set a non-default FIDO2 PIN on both tokens before generating keys.
2. Generate distinct per-token keys (never share one token across people):
   - Default (non-resident key handle file + hardware token): `ssh-keygen -t ed25519-sk -O verify-required -C "<user>-primary-<token-id>" -f <key-path>` (omit `-O verify-required` only where the threat model requires touch without PIN; state which policy is chosen).
   - Resident/discoverable keys (`-O resident`) when operators move across clean workstations; note that resident keys require stricter PIN hygiene.
3. Repeat on the **offline recovery** token with a distinct label (`<user>-recovery-<token-id>`).
4. Record only public keys, key fingerprints (`ssh-keygen -lf`), token serial/label, owner, and policy (`touch`, `PIN+touch`) in the access inventory.

### VPN (PIV / X.509 client certificate)

1. Change default PIV PIN, PUK, and management key on both tokens.
2. Generate the private key **on-token** (ECC P-256, never exported) with explicit PIN and touch policies (`pin-policy=once` or `always`, `touch-policy=always` or `cached`).
3. Generate a CSR from the token, sign it with the internal VPN CA (individual attributable CN/SAN, bounded validity period, revocation endpoint configured), and load the signed certificate onto the token.
4. Repeat for the recovery token (or maintain a tested documented recovery issuance procedure).

## Phase 3: Parallel deployment & live login proof

Keep your current authenticated session open throughout this phase.

1. Deploy **both** the primary and recovery hardware public keys to the target host(s) alongside existing keys first (do not remove old keys yet).
2. From a separate terminal/session, test live authentication with the **primary** token (`ssh -i <primary-sk-key> -o IdentitiesOnly=yes <user>@<host>`). Confirm physical touch (and PIN if `verify-required` is set) is actually prompted and accepted.
3. Unplug the primary token, plug in the **recovery** token, and confirm live login succeeds with it too.
4. For PIV VPN, complete an end-to-end VPN handshake (challenge → PIN + touch → gateway certificate validation) from a real client and verify access to an authorized endpoint — and denial to an unauthorized segment.

## Phase 4: Enforcement & legacy key retirement

Proceed only after Phase 3 proves both tokens work end to end:

1. **Retire reusable software keys:** remove legacy non-hardware public keys from target user accounts (keep an active verified session open while updating).
2. **Enforce hardware-backed algorithms (optional/high-assurance):** in an sshd drop-in configuration, restrict accepted key algorithms to security-key types (e.g. `PubkeyAcceptedAlgorithms sk-ssh-ed25519@openssh.com,sk-ssh-ed25519-cert-v01@openssh.com`), and enforce `PubkeyAuthOptions verify-required` when PIN verification is required server-side.
3. Validate syntax with `sshd -t` before reloading SSH, then open a fresh hardware-backed SSH session to prove access works and verify a retired software key is rejected.
4. Mirror the configuration in IaC/Ansible if the host is provisioned centrally.

## Phase 5: Revocation drill & lifecycle handoff

An identity system without tested revocation fails when a token is lost or someone leaves:

1. Verify how a single lost/compromised token is revoked immediately:
   - SSH: remove the individual token's public key across hosts (or publish it in an SSH `RevokedKeys` KRL) without affecting the operator's recovery token.
   - VPN: revoke the client certificate via CRL/OCSP and confirm the VPN gateway rejects a fresh connection attempt using the revoked cert.
2. Confirm the offline recovery token is stored securely away from the primary workstation and documented in the team's access register.

## Output

- **Enrolled tokens:** owner, token label, key type (`ED25519-SK` / PIV `ECC P-256`), touch/PIN policy, and public fingerprint (no secrets/PINs).
- **Live proof:** verified login results for both primary and recovery tokens, plus software-key rejection test if enforced.
- **Control status:** SSH (`Verified` / `Partial` / `Planned`), VPN (`Verified` / `Provisioning Tested` / `In Progress` / `Planned`), Revocation (`Tested` / `Documented-Untested`).
- **Follow-ups:** IaC sync, remaining hosts/users to migrate, or client compatibility gaps.
