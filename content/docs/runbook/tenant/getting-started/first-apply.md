---
title: "First Apply"
weight: 3
aliases:
  - /docs/runbook/building-recovery/verify-tenants/
  - /docs/runbook/substrate/building-recovery/verify-tenants/
---

# First Apply

## Lay out a repository

**You're free to organize your project however you like, in one repository or several; one
convention we've found works well is to keep your firmware, your app and your tenant's Terraform
together in a single repository.** With the tenant under `infra/`, beside the code it runs, a feature that touches the
device, the service it hands its work to and the infrastructure under both is one pull request,
with nothing to keep in step across repositories. EdS and Ma Bell are laid out this way. Name the
repository whatever suits your project; nothing depends on it.

```
<your-project>/
├── Makefile                    # make help: where each part runs, and the commands that put it there
├── firmware/                   # what runs on the Pico W or ESP32: make flash
├── app/                        # the service your device hands its heavier work to: make deploy
└── infra/                      # your tenant: make tenant
    ├── main.tf
    ├── deevnet-root-ca.pem     # from your setup bundle; gitignored is fine, it is not secret
    ├── .gitignore              # *.tfstate*, .terraform/
    ├── Makefile                # optional; tdemo's sets the endpoint and CA, and guards the copy
    └── tenant.ps1              # optional; tdemo's Makefile for Windows PowerShell
```

**A setup bundle from your admission already holds this layout, ready to run.** Its `<name>/`
folder has the tenant in `infra/`, a starter Pico W program in `firmware/` and a starter app in
`app/` that talk to each other as they are, and a `Makefile` (`project.ps1` on Windows) whose
`make help` says where each part runs: your firmware on your device, your app on your tenant's
backend workload at the site, your tenant in the Deevnet API.

**However you lay it out, the reference tenant,
[`deevnet-tenant-tdemo`](https://github.com/deevnet/deevnet-tenant-tdemo), makes a good start for
your tenant's directory.** Copy in its `.tf` files, `Makefile`, `tenant.ps1` and `.gitignore` (or
clone it whole, if you'd rather keep the tenant in a repository of its own), run
`make new NAME=<your name>` there (on Windows,
`powershell -ExecutionPolicy Bypass -File tenant.ps1 new -Name <your name>`), and copy
`deevnet-root-ca.pem` beside them. That makes the copy yours, and tdemo's README takes you from
here to a device, a workload and your state in the store.

The one thing Deevnet asks is that your tenant lives in your own code, not inside a Deevnet
repository ([ADR-0006](/docs/architecture/decisions/tenant-model/0006-tenant-code-boundary/)).

## The minimum: one resource

```hcl
terraform {
  required_version = ">= 1.5"
  required_providers {
    deevnet = { source = "deevnet/deevnet", version = "~> 0.5" }
  }
}

# Reads DEEVNET_API_ENDPOINT, DEEVNET_API_TOKEN, DEEVNET_API_CACERT
provider "deevnet" {}

resource "deevnet_tenant" "this" {
  name = "bench1"            # exactly the name you were admitted with
}

output "api_token" {
  value     = deevnet_tenant.this.api_token
  sensitive = true
}
```

Everything else — workloads, names, Wi-Fi keys, devices, broker accounts — hangs off
`deevnet_tenant.this.name` and is added to this same configuration later.

## Apply

```bash
export DEEVNET_API_ENDPOINT=https://api.mobile.deevnet.net
export DEEVNET_API_CACERT=$PWD/deevnet-root-ca.pem
export DEEVNET_API_TOKEN=<the enrollment token>

terraform init
terraform plan
terraform apply
```

On Windows, in PowerShell:

```powershell
$env:DEEVNET_API_ENDPOINT = 'https://api.mobile.deevnet.net'
$env:DEEVNET_API_CACERT   = "$PWD\deevnet-root-ca.pem"
$env:DEEVNET_API_TOKEN    = '<the enrollment token>'

terraform init
terraform plan
terraform apply
```

The apply **spends the enrollment token**, the API allocates your tenant an index, and the
substrate builds your network, DNS zone, state-store access and log partitions. It takes under a
minute.

## Switch to your own token

From now on the credential is your tenant's own token, which your state holds:

```bash
export DEEVNET_API_TOKEN=$(terraform output -raw api_token)
```

```powershell
$env:DEEVNET_API_TOKEN = terraform output -raw api_token
```

After `state-backend`, `terraform output` needs the state store credentials. The `Makefile` and
`tenant.ps1` load `.backend.env` automatically, but a bare `terraform output` in your shell does
not. Source it first:

```bash
export $(cat .backend.env | xargs)        # bash
```

```powershell
Get-Content .backend.env | ForEach-Object {
  if ($_ -match '^(\w+)=(.*)$') {
    Set-Item "env:$($Matches[1])" $Matches[2]
  }
}
```

Put the token line (and the `.backend.env` sourcing, once you have it) in whatever you use to set
up a shell for this project. If a later command says `No API token`, this is the line that is
missing. If a bare `terraform` command says *"The Access Key Id you provided does not exist in our
records"*, the `.backend.env` sourcing is missing: without it, Terraform tries the state store with
whatever AWS keys your shell already holds.

{{< hint warning >}}
**Your Terraform state now holds every credential the tenant was issued**, and for most of them it
is the only copy ([ADR-0015](/docs/architecture/decisions/tenant-model/0015-tenant-onboarding-through-api/) §4).
Never commit it. Losing it means asking the operator to restore what the API can, and re-issuing the
rest — which for a device means reflashing it. Once the tenant matters, move the state into the
[state store](/docs/runbook/tenant/services/state-store/).
{{< /hint >}}

## Check it worked

```bash
terraform plan -detailed-exitcode     # exit 0: your declaration and the substrate agree
terraform state show deevnet_tenant.this | grep -E 'index|subnet|gateway|dns_zone'
# PowerShell: terraform state show deevnet_tenant.this | Select-String 'index|subnet|gateway|dns_zone'
```

You should see an index, a `/24` inside `10.20.128.0/18`, its `.1` as the gateway, and
`<name>.mobile.deevnet.net` as your zone. That is a tenant. Next:
[the walkthrough](/docs/runbook/tenant/walkthrough-mqtt-device/) puts a device on it.

Checks worth running once you have a workload and names:

| Check | How | Expected |
|---|---|---|
| Names | `dig <record>.<name>.mobile.deevnet.net +short` from `DVNTM-TD` | your address |
| Gateway and egress | from your workload: `ping <gateway>`, `curl -sI https://fedoraproject.org` | both answer |
| Logs | write a line with your ingest token and read it back with your read token ([Logs](/docs/runbook/tenant/services/logs/)) | the line comes back |
