# Hermes VPS + Tailscale Company Tailnet Migration Packet - 2026-06-05

**Status:** Ready for operator/admin review; blocked on company Tailnet approval and `tagOwners` policy.

**Scope:** Move the existing Phase 0 Hostinger fixture VPS from the temporary `humanintheloop.ph` Tailnet to the company-controlled `chiefaiofficer.com` Tailnet without adding Tailnet auth keys, production credentials, Hermes runtime, A4 activity, Pinecone, BigQuery, transcript retrieval, Slack, Drive, n8n, webhooks, or schedulers.

## Current Verified State

| Field | Value |
|---|---|
| VPS public fallback | `sb-operator@<hostinger-public-ip>` |
| Current temporary Tailnet | `humanintheloop.ph` |
| Current VPS Tailnet node | `sb-hermes-phase0-fixture` |
| Current VPS Tailnet IP | `100.95.19.17` |
| Windows operator node | `desktop-svkjhpv` |
| Windows operator Tailnet IP | `100.80.171.111` |
| SSH posture | `PermitRootLogin no`, `PasswordAuthentication no`, key-only `sb-operator` |
| Rate limiting | `fail2ban` `sshd` jail active |
| Tailscale SSH | Off |
| Tailnet auth key material | None created, copied, stored, or transmitted |

Current evidence is recorded in `reports/hermes-vps-tailscale-phase0-setup-receipt-2026-06-05.md`.

## Preconditions

All preconditions must be true before migration:

1. `joshdelos@chiefaiofficer.com` is approved in the `chiefaiofficer.com` Tailnet.
2. The company Tailnet admin confirms the operator can add server fixtures or owns the specific tag below.
3. The company Tailnet policy defines `tag:sb-phase0-fixture` in `tagOwners`.
4. Public fallback SSH to `sb-operator@<hostinger-public-ip>` works before starting. Keep the actual IP in an operator-local note or private receipt reference, not in this runnable migration packet.
5. Hostinger console access remains available as emergency recovery.
6. No production substrate credentials exist on the VPS.

Admin request text:

```text
Please approve joshdelos@chiefaiofficer.com for the chiefaiofficer.com Tailnet and authorize a Phase 0 fixture server tag:

tag:sb-phase0-fixture

The tag is for the Hostinger Ubuntu fixture VPS named sb-hermes-phase0-fixture. It is infrastructure-only and must not receive production substrate credentials, Hermes runtime access, Pinecone, BigQuery, transcript, Slack, Drive, n8n, webhook, or scheduler permissions.
```

Recommended company Tailnet policy snippet:

```json
{
  "tagOwners": {
    "tag:sb-phase0-fixture": [
      "joshdelos@chiefaiofficer.com"
    ]
  }
}
```

If company policy already uses admin groups, prefer the relevant group:

```json
{
  "tagOwners": {
    "tag:sb-phase0-fixture": [
      "group:tailnet-admins"
    ]
  }
}
```

Do not proceed if the company Tailnet rejects `tag:sb-phase0-fixture`. Do not join the VPS to the company Tailnet as an untagged broad-access server unless a separate approval explicitly permits that degraded posture.

## Migration Commands

Run the migration through public fallback SSH, not the existing Tailnet IP. The existing Tailnet session will drop when `tailscale logout` runs.

Preflight from Windows:

```powershell
$HOSTINGER_PUBLIC_IP = '<lookup privately from operator note or prior private receipt>'
ssh -i "$env:USERPROFILE\.ssh\sb_phase0_hostinger_20260605_025629" -o IdentitiesOnly=yes "sb-operator@$HOSTINGER_PUBLIC_IP" "whoami; hostname; tailscale status --self; tailscale ip -4; sudo sshd -T | grep -E '^(permitrootlogin|passwordauthentication|kbdinteractiveauthentication|pubkeyauthentication) '; systemctl is-active tailscaled; systemctl is-active fail2ban"
```

Start migration from Windows:

```powershell
$HOSTINGER_PUBLIC_IP = '<lookup privately from operator note or prior private receipt>'
ssh -i "$env:USERPROFILE\.ssh\sb_phase0_hostinger_20260605_025629" -o IdentitiesOnly=yes "sb-operator@$HOSTINGER_PUBLIC_IP"
```

Then run on the VPS:

```bash
whoami
hostname
sudo tailscale status
sudo tailscale logout
sudo tailscale up \
  --hostname=sb-hermes-phase0-fixture \
  --advertise-tags=tag:sb-phase0-fixture \
  --accept-routes=false \
  --accept-dns=false
```

Open the printed Tailscale login URL in a local browser and authenticate as `joshdelos@chiefaiofficer.com` into the `chiefaiofficer.com` Tailnet. Stop if the browser shows an unexpected Tailnet, unexpected account, admin approval prompt that cannot be satisfied, or a tag authorization error.

Post-join verification on the VPS:

```bash
tailscale status
tailscale ip -4
tailscale netcheck
resolvectl status | sed -n '1,80p'
sudo sshd -T | grep -E '^(permitrootlogin|passwordauthentication|kbdinteractiveauthentication|pubkeyauthentication) '
systemctl is-active tailscaled
systemctl is-active fail2ban
sudo fail2ban-client status sshd
```

Post-join verification from Windows:

```powershell
& 'C:\Program Files\Tailscale\tailscale.exe' status
ssh -i "$env:USERPROFILE\.ssh\sb_phase0_hostinger_20260605_025629" -o IdentitiesOnly=yes sb-operator@<new-company-tailnet-ip>
ssh -i "$env:USERPROFILE\.ssh\sb_phase0_hostinger_20260605_025629" -o IdentitiesOnly=yes root@<new-company-tailnet-ip>
```

Expected results:

- Windows status shows `desktop-svkjhpv` and `sb-hermes-phase0-fixture` in the company Tailnet.
- VPS Tailnet IP is a new company Tailnet IP.
- `sb-operator` SSH succeeds over the new Tailnet IP.
- `root` SSH fails with `Permission denied (publickey)`.
- Public fallback `sb-operator@<hostinger-public-ip>` still works.
- `PermitRootLogin no` and `PasswordAuthentication no` remain effective.
- `fail2ban` remains active.
- DNS remains on the host's expected resolver path; company Tailnet DNS is not accepted by default in this migration packet.
- The stale `sb-hermes-phase0-fixture` node is removed from the temporary `humanintheloop.ph` Tailnet after company Tailnet verification succeeds.

Temporary Tailnet cleanup after successful company verification:

1. Sign in to the `humanintheloop.ph` Tailscale admin console as the temporary Tailnet owner.
2. Open **Machines**.
3. Find the old `sb-hermes-phase0-fixture` device entry.
4. Confirm it is offline or no longer the active company Tailnet node.
5. Remove the stale machine entry.
6. Record the cleanup timestamp, actor, and screenshot or console evidence in the follow-up migration receipt.

## Rollback

If company Tailnet join fails but public SSH still works:

```bash
sudo tailscale logout
sudo tailscale up \
  --hostname=sb-hermes-phase0-fixture \
  --accept-routes=false \
  --accept-dns=false
```

Open the printed browser URL and authenticate back into the temporary `humanintheloop.ph` Tailnet only if the company migration must be abandoned. Record the rollback in a receipt.

If both Tailnet and public SSH fail, use Hostinger console recovery only. Do not weaken SSH hardening without recording a break-glass receipt.

## Stop Lines Retained

- No production substrate secrets, service-account keys, API keys, OAuth tokens, Tailnet auth keys, Pinecone keys, BigQuery keys, Slack tokens, Drive OAuth tokens, n8n credentials, or helper credentials on the VPS.
- No Hermes Phase 1 launch, smoke, promotion, analyzer activation, Slack posting, proposal lifecycle mutation, or production canary.
- No A4 fire, A4 backfill, reclaim-history run, clone-to-live promotion, or A4 workflow mutation.
- No grant seeding in `hermes_authorization`, `hermes_conference_visibility`, `client_scope_assignments`, or equivalent authorization tables.
- No Pinecone writes, raw Pinecone reads, namespace mutation, metadata populate-pass, broad `fetch`, or unfiltered `describe_index_stats`.
- No BigQuery DML, BigQuery DDL, stored-procedure apply, view migration, grant update, or base-table read.
- No transcript retrieval, transcript hydration, verbatim citation retrieval, Drive transcript reads, or transcript snippet display.
- No Slack, Drive, n8n, webhook, scheduler, or production workflow mutation.

## Acceptance Criteria

- Company Tailnet approval for `joshdelos@chiefaiofficer.com` is recorded.
- Company Tailnet policy includes `tag:sb-phase0-fixture` in `tagOwners`.
- VPS joins `chiefaiofficer.com` Tailnet with `tag:sb-phase0-fixture`.
- New VPS Tailnet IP is recorded in a follow-up receipt.
- Temporary `humanintheloop.ph` Tailnet device entry is removed after successful company migration.
- `sb-operator` SSH succeeds over new Tailnet IP and public fallback.
- Direct root SSH remains denied.
- `tailscaled` and `fail2ban` remain active.
- No Tailnet auth key is created, copied, stored, or transmitted.
- Phase 0 stop lines remain intact.

## Sources

- `reports/hermes-vps-tailscale-phase0-setup-receipt-2026-06-05.md`
- `reports/hermes-vps-tailscale-phase0-deployment-packet-2026-06-04.md`
- `reports/hermes-phase0-hitl-ops-task-packet-2026-05-29.md`
- Tailscale policy syntax: https://tailscale.com/kb/1337/acl-syntax/
- Tailscale tags: https://tailscale.com/docs/features/tags
- Tailscale CLI: https://tailscale.com/docs/reference/tailscale-cli
- `tailscale up`: https://tailscale.com/docs/reference/tailscale-cli/up
