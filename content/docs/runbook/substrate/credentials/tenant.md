---
title: "Tenant Credentials"
weight: 4
---

# Tenant Credentials

Rotating the credentials the Deevnet API issues to tenants, and the key that signs their tokens. A
tenant holds the authoritative copy of its own credentials, so **the operator never rotates one without
the tenant**: the tenant's next apply would send the old value back, or stop working.

---

## The handshake

**Agree the moment, issue the new value, let the tenant take it up, then confirm the old one is
refused.** Where two values can exist at once, the tenant moves before the old one is removed: a second
Wi-Fi key, broker account or bucket key under a new name is an overlap. Where only one can exist, the
service is down for that tenant from the reissue until it has the new value, so agree a time.

If the credential was exposed outside Deevnet, don't wait for the tenant: reissue it and tell them.

---

## What can be rotated

| Credential | Who | How | What drops |
|---|---|---|---|
| State-store secret | Operator | `make reissue-state-secret NAME=<tenant>`, in a work session ([Reissuing a state secret](/docs/runbook/substrate/tenant-admission/#reissuing-a-state-secret)) | The tenant's Terraform, until it has the new secret |
| Admission Wi-Fi key | Operator | `make rotate-wifi-key NAME=<tenant>` ([Rotating a tenant's Wi-Fi key](/docs/runbook/substrate/tenant-admission/#rotating-a-tenants-wi-fi-key)) | Every computer that joined with it |
| A Wi-Fi key the tenant declared | Tenant | `terraform apply -replace=<the key's resource>` ([Wi-Fi Keys](/docs/runbook/tenant/services/wifi-keys/#rotating-it)) | Every device holding it, until it is reflashed |
| Broker account | Tenant | `terraform apply -replace=<the account's resource>` | That device, until it has the new password |
| Bucket key | Tenant | `terraform apply -replace=<the key's resource>`, for a `deevnet_bucket_key` | Whatever uses that key |
| Secret reader | Tenant | `terraform apply -replace=<the reader's resource>`, then push the new IDs to the workload | That workload's next secret read |
| A secret's value | Tenant | A new value and a higher `data_wo_version` ([Secrets](/docs/runbook/tenant/services/secrets/#rotate-revoke-recover)) | Nothing |

---

## What has no supported rotation

**The API has no way to reissue these to a live tenant:**

- the tenant's API token
- its DNS update (TSIG) key
- its log ingest and read tokens
- its dashboard password

`make reconcile` does not rotate them: it puts back the values the registry already holds. **Replacing one
today means removing the tenant and admitting it again**
([Tenant Removal](/docs/runbook/substrate/tenant-removal/),
[Tenant Admission](/docs/runbook/substrate/tenant-admission/)), which destroys what the tenant runs and
reissues everything it holds. If the exposure does not justify that, record it in the
[risk register](/docs/policies/risk-management/risk-register/) as the policy asks.

Don't edit the registry or the backends by hand to force one. The tenant's Terraform state holds the old
value and sends it back on a restore.

---

## The tenant-token signing key

**Changing this key makes every tenant's API token invalid at once, and there is no supported way to give
a live tenant a new one.** It also ends a tenant's ability to restore itself from its state, because a
restore presents a token signed with the old key. Rotate it only when the key itself was exposed: whoever
holds it can make a token for any tenant that is not registered.

A registered tenant is accepted only with the one token whose hash the registry holds, so a forged token
does not reach a live tenant. That limits an exposure while a rotation is prepared.

**Changes together:** `vault_deevnet_api_token_hmac_key` in `group_vars/deevnet_api/vault.yml`, the API's
copy in OpenBao, and every tenant's token.

1. Agree it with every tenant. Each one is removed and admitted again, so plan it as a rebuild of
   everything tenants run.
2. Each tenant keeps its repository and copies out any data it needs.
3. Remove each tenant while its token still works
   ([Tenant Removal](/docs/runbook/substrate/tenant-removal/)).
4. Put the new key in the vault (`head -c 32 /dev/urandom | base64`), and lock it in.
5. Deploy the API, in a work session.
6. Admit each tenant again. Each applies its Terraform from its repository.

**Verify:** every tenant plans clean with its new token, and an old token is refused with 401.
