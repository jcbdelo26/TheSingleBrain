# Hermes VPS + Tailscale Phase 0 Setup Receipt - 2026-06-05

**Status:** Phase 0 fixture VPS access verified, Tailscale private access established, non-root operator access enabled, direct root SSH disabled, and public SSH rate limiting installed.

**Receipt scope:** Evidence only. This receipt does not authorize Hermes Phase 1, A4 fire, grant seeding, Pinecone writes or raw reads, BigQuery DML/DDL, transcript retrieval, Slack/Drive/n8n mutation, webhook/scheduler changes, or production credential placement.

## Verified Infrastructure

| Field | Value |
|---|---|
| Hostinger public SSH target | `sb-operator@152.239.117.6` |
| OS hostname | `sb-hermes-phase0-fixture` |
| Operating system evidence | `Linux sb-hermes-phase0-fixture 6.8.0-111-generic #111-Ubuntu SMP PREEMPT_DYNAMIC Sat Apr 11 23:16:02 UTC 2026 x86_64 GNU/Linux` |
| Evidence timestamp | `2026-06-05T04:45:23Z` |
| Tailscale tailnet | `humanintheloop.ph` |
| Tailnet posture | Temporary personal-tailnet Phase 0 access only |
| VPS Tailscale node | `sb-hermes-phase0-fixture` |
| VPS Tailscale IP | `100.95.19.17` |
| Windows operator node | `desktop-svkjhpv` |
| Windows operator Tailscale IP | `100.80.171.111` |
| Linux operator account | `sb-operator` |
| Operator sudo policy | Phase 0 `NOPASSWD` sudo in `/etc/sudoers.d/90-sb-operator-phase0` |
| Tailscale login method | Manual browser login |
| Tailnet auth key material | None created, copied, stored, or transmitted |
| Advertised tag | None; `tag:sb-phase0-fixture` deferred until company Tailnet migration |
| Advertised routes | None |
| Tailscale SSH | Off |

## SSH Hardening Receipt

Password-based SSH was disabled after key-based access was verified over both public SSH and Tailscale SSH-over-IP. Direct root SSH was then disabled after `sb-operator` login and sudo were verified over both paths.

Effective SSH posture:

```text
permitrootlogin no
pubkeyauthentication yes
passwordauthentication no
kbdinteractiveauthentication no
```

Direct root login by SSH public key is no longer permitted. The current operator path is `sb-operator` with the Phase 0 SSH key, plus sudo for host administration.

Applied remote SSH files:

```text
/etc/ssh/sshd_config.d/99-sb-phase0-key-only.conf
/etc/ssh/sshd_config.d/99-sb-phase0-key-only.conf.sb-operator-bak
/etc/ssh/sshd_config.d/50-cloud-init.conf
/etc/ssh/sshd_config.d/50-cloud-init.conf.sb-phase0-bak
/etc/sudoers.d/90-sb-operator-phase0
/etc/fail2ban/jail.d/sshd-phase0.conf
```

Verification results:

```text
TAILNET_OPERATOR_OK=sb-hermes-phase0-fixture
PUBLIC_OPERATOR_OK=sb-hermes-phase0-fixture
root@100.95.19.17: Permission denied (publickey).
root@152.239.117.6: Permission denied (publickey).
FAIL2BAN_SSHD_STATUS=active
FAIL2BAN_SSHD_CURRENTLY_BANNED=0
```

The failed root attempts are expected evidence that direct root SSH is disabled. Password authentication remains disabled.

## Network Listener Evidence

Observed listeners after Tailscale join and SSH hardening:

```text
udp 0.0.0.0:41641      tailscaled
udp [::]:41641         tailscaled
tcp 0.0.0.0:22         sshd
tcp [::]:22            sshd
tcp 100.95.19.17:53759 tailscaled
tcp [fd7a:115c:a1e0::703b:1312]:58297 tailscaled
```

Public SSH remains exposed on port 22 with key-only authentication, but the `fail2ban` `sshd` jail is now active. The jail ignores local loopback and Tailscale CGNAT space (`100.64.0.0/10`) so Tailnet operator access is not throttled by public-IP scanning noise.

Local-only system listeners remained present for resolver and Hostinger malware-scanner agent surfaces:

```text
127.0.0.54:53          systemd-resolve
127.0.0.53:53          systemd-resolve
127.0.0.1:1721         monarx-agent
127.0.0.1:65529        monarx-agent
```

No app server, database service, Docker manager, Hermes runtime, Pinecone connector, BigQuery connector, Slack/Drive/n8n adapter, webhook, or scheduler listener was introduced.

## Current Operator Commands

Connect over Tailscale:

```powershell
ssh -i "$env:USERPROFILE\.ssh\sb_phase0_hostinger_20260605_025629" -o IdentitiesOnly=yes sb-operator@100.95.19.17
```

Fallback public SSH, still key-only:

```powershell
ssh -i "$env:USERPROFILE\.ssh\sb_phase0_hostinger_20260605_025629" -o IdentitiesOnly=yes sb-operator@152.239.117.6
```

Check local Tailnet status:

```powershell
& 'C:\Program Files\Tailscale\tailscale.exe' status
```

## Stop Lines Retained

- No production substrate secrets, service-account keys, API keys, OAuth tokens, Tailnet auth keys, Pinecone keys, BigQuery keys, Slack tokens, Drive OAuth tokens, n8n credentials, or helper credentials on the VPS.
- No Hermes Phase 1 launch, smoke, promotion, analyzer activation, Slack posting, proposal lifecycle mutation, or production canary.
- No A4 fire, A4 backfill, reclaim-history run, clone-to-live promotion, or A4 workflow mutation.
- No grant seeding in `hermes_authorization`, `hermes_conference_visibility`, `client_scope_assignments`, or equivalent authorization tables.
- No Pinecone writes, raw Pinecone reads, namespace mutation, metadata populate-pass, broad `fetch`, or unfiltered `describe_index_stats`.
- No BigQuery DML, BigQuery DDL, stored-procedure apply, view migration, grant update, or base-table read.
- No transcript retrieval, transcript hydration, verbatim citation retrieval, Drive transcript reads, or transcript snippet display.
- No Slack, Drive, n8n, webhook, scheduler, or production workflow mutation.

## Required Follow-Up

- Migrate the VPS from the temporary `humanintheloop.ph` Tailnet to the company-controlled Tailnet before Hermes Phase 1 or any production substrate credential work.
- Reintroduce `tag:sb-phase0-fixture` only after company Tailnet `tagOwners` authorizes the operator or automation identity.
- Review the temporary Phase 0 `NOPASSWD` sudo policy during company Tailnet migration and replace it if company policy requires passworded sudo, PAM-backed sudo, or a narrower command allowlist.
- Keep public SSH open until company Tailnet migration and operator access redundancy are verified; only then consider Hostinger/public firewall restriction.
