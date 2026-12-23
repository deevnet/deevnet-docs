---
title: "CHG-0117: A Project Scaffold in the Setup Bundle"
weight: -117
---

# CHG-0117: A Project Scaffold in the Setup Bundle

| | |
|---|---|
| **Date** | 2026-12-10 |
| **Change type** | Deployment |
| **Classification** | Routine |
| **Status** | Planned |
| **Window** | About an hour, operator at the Builder, a Pico W if one is at hand. No outage: a script change on the Builder, and one test tenant built and destroyed again |
| **Site** | mobile |
| **Systems** | `dv00bld001p01` (the admission script runs here, and the test project is applied and deployed from here). The Deevnet API takes one test admission; the test tenant gets a backend workload, broker accounts and a Wi-Fi key, all destroyed in Step 5 |
| **Automation** | `deevnet.mgmt`: `scripts/skeleton/` and `make admit` ([mgmt#165](https://github.com/deevnet/ansible-collection-deevnet.mgmt/pull/165)). The project's own `make tenant`, `make deploy`, `make logs`, `make flash` |
| **Risk** | Low. Most likely to go wrong: `make deploy` failing against a real workload in a way the Builder's dry runs could not show, which leaves the tenant deploying by hand as the guide describes |
| **Related changes** | [CHG-0116](/docs/changes/2026/0116-setup-bundle-v2/) (the skeleton project and tools on the card) |
| **Related incidents** | None |
| **Related runbooks** | [Tenant Admission](/docs/runbook/substrate/tenant-admission/), [Deploy Your App to a Workload](/docs/runbook/tenant/deploy-your-app/) |

---

## Summary

**The skeleton project in the setup bundle now says where each part runs, and puts it there.**
After [CHG-0116](/docs/changes/2026/0116-setup-bundle-v2/), a tenant's bundle held `firmware/`,
`app/` and `infra/`, but only `infra/` held anything to run. That the app goes onto a backend
workload at the site, and later onto a Pi of the tenant's own, was in the guide and nowhere in the
folder. After this change, `<name>/` also holds:

- **A `Makefile`** whose `make help` is the map: the firmware runs on the device, the app on the
  tenant's backend workload at the site (by name), the tenant in the Deevnet API. Its targets do
  what the guide does by hand: `make tenant`, `make flash`, `make app`, `make run`, `make deploy`
  (the site's workload, or `HOST=` a backend of the tenant's own), `make logs`. **`project.ps1`**
  has the same targets for Windows PowerShell, with no make, bash or python.
- **A starter app** in `app/`: Python with paho-mqtt, in a container, reading every setting from
  `kit.env`. It reads each device's telemetry and answers with a command.
- **A starter Pico W program** in `firmware/`: the device walkthrough's, reading its Wi-Fi and
  broker login from a `secrets.py` that `make flash` writes from the tenant. It sends its
  temperature and switches its LED on the app's answer, so the two work together as they are.
- **A line for the tenant's SSH key** in `infra/terraform.tfvars`, which `make deploy` needs, and
  a walkthrough step to set it before the first apply.

## Goal

- `make admit` writes a bundle whose `<name>/` has the Makefile, `project.ps1`, the starter app and
  firmware, and the `ssh_keys` line
- From that project, on the Builder: `make tenant` applies the tenant, `make deploy` puts the app on
  its backend workload, and the app answers a device's telemetry with a command
- `make flash` puts the firmware on a Pico W, which joins the tenant's Wi-Fi and lights its LED on
  the app's answer (if a Pico W is at hand; otherwise a follow-up)

## Scope

**In scope:** the scaffold in the bundle, the walkthrough, the Tenant Admission runbook, First Apply
and Deploy Your App.
**Out of scope:** an ESP32 starter; `make deploy HOST=` against a backend of a tenant's own (no
take-home backend is running to try it on); the walkthrough's raw `terraform` first apply, which
stays as it is.

## Risk and impact

| Risk | Where | Guard |
|---|---|---|
| `make deploy` fails on a real workload | the tenant's first deploy | Tried end to end in Steps 3 and 4; the guide's steps by hand stay |
| A test tenant left running | Step 5 | Step 5 destroys it; `make remove-tenant` is the fallback |
| `project.ps1` untried | Windows tenants | No PowerShell on the Builder; a follow-up until it is run on Windows |

## Prerequisites

- [x] [mgmt#165](https://github.com/deevnet/ansible-collection-deevnet.mgmt/pull/165) merged.
  Merged 2026-12-12.
- [ ] A work session open for Step 2: `ANSIBLE_ASK_VAULT_PASS=true make bao-open`, closed after
- [ ] The operator's own SSH key in the Builder's agent (`ssh-add -L`), not the factory maintenance key
- [ ] A Pico W with MicroPython 1.23 or later, and `mpremote`, if one is at hand

## Procedure

### Step 1: Update the Builder

**Run:**

```bash
cd /srv/dvnt/ansible-collection-deevnet.mgmt && git switch main && git pull
ls scripts/skeleton
```

**Verify:**

1. `scripts/skeleton/` holds `Makefile`, `project.ps1`, `app/` and `firmware/`

**Undo:** [Undo Step 1](#undo-step-1)

### Step 2: A test tenant from its own bundle

Admit `scaftest`, unpack its bundle as a tenant would, put the operator's key in `ssh_keys`, and
make the first apply with the project's `make tenant`.

**Run:**

```bash
make admit NAME=scaftest
T=$(mktemp -d) && cd $T && unzip -q ~/scaftest-setup-bundle.zip && cd scaftest-setup-bundle/scaftest
make help
# in infra/terraform.tfvars: ssh_keys = ["<the operator's own key, from ssh-add -L>"]
export DEEVNET_API_TOKEN=<the enrollment token from ~/scaftest-admission.txt>
make -C infra init && AUTO=1 make tenant
```

**Verify:**

1. `make help` names `backend.scaftest.mobile.deevnet.net`
2. The apply completes, and `terraform -chdir=infra output backend` shows the workload

**Undo:** [Undo Step 2](#undo-step-2)

### Step 3: Deploy the starter app

**Run:**

```bash
make deploy
make logs                 # Ctrl-C after the first lines
```

**Verify:**

1. `make deploy` ends `my-app running on tenant@backend.scaftest.mobile.deevnet.net`
2. `make logs` shows `connected to mqtt.mobile.deevnet.net as scaftest-backend`

**Undo:** none needed: Step 5 destroys the workload

### Step 4: A device talks to it

With a Pico W: `make flash`, and the board's LED follows the app's answer to its temperature, which
`make logs` shows. Without one, play the device from the Builder with its broker login: publish a
reading as `pico-1`, and receive the app's command.

**Run (without a Pico W):**

```bash
make firmware-config      # writes firmware/secrets.py for pico-1
podman run --rm -v "$PWD/firmware/secrets.py:/s/secrets.py:ro" -v "$PWD/infra/deevnet-root-ca.pem:/s/ca.pem:ro" \
  --entrypoint python my-app -c '
import json, sys, time, paho.mqtt.client as m
sys.path.insert(0, "/s"); from secrets import TENANT, DEVICE, USER, PASS, BROKER
got = []
c = m.Client(m.CallbackAPIVersion.VERSION2, client_id=f"{USER}-test")
c.username_pw_set(USER, PASS); c.tls_set(ca_certs="/s/ca.pem")
c.on_message = lambda c, u, msg: got.append(msg.payload.decode())
c.connect(BROKER, 8883); c.subscribe(f"{TENANT}/sensors/{DEVICE}/command"); c.loop_start(); time.sleep(2)
c.publish(f"{TENANT}/sensors/{DEVICE}/telemetry", json.dumps({"temp_c": 30.0})); time.sleep(5)
print("command:", got); sys.exit(0 if got else 1)'
rm firmware/secrets.py firmware/deevnet-root-ca.der
```

**Verify:**

1. The device receives `{"led": "on"}` (the Pico W's LED lights, or the run prints it)
2. `make logs` shows the reading and the command: `pico-1: {'temp_c': 30.0} -> {'led': 'on'}`

**Undo:** none needed

### Step 5: Destroy the test tenant

**Run:**

```bash
AUTO=1 make -C infra destroy
cd ~ && rm -rf "$T" && rm -f ~/scaftest-admission.txt ~/scaftest-setup-bundle.zip
```

**Verify:**

1. The destroy completes; the API no longer lists `scaftest`

**Undo:** none needed

## Verification

Steps 2 to 4's checks are the acceptance: a real admission's project, applied, deployed and
answering a device, all with the project's own commands.

## Undo

### Undo Step 2

`AUTO=1 make -C infra destroy` from the test project; if its state is lost,
`make remove-tenant NAME=scaftest` from `deevnet.mgmt`. If the admission was never spent,
`make unadmit NAME=scaftest`.

### Undo Step 1

Revert mgmt#165 and pull again: the bundle goes back to CHG-0116's skeleton.

## To close

**This change closes when every item below is done.** One line each: the steps and the check.

- [ ] Step 1: Update the Builder
- [ ] Step 2: A test tenant from its own bundle
- [ ] Step 3: Deploy the starter app
- [ ] Step 4: A device talks to it
- [ ] Step 5: Destroy the test tenant
- [ ] Verification: the app on the workload answered a device's telemetry with a command

## Outcome

*Completed after the change has run.*

| When | Steps | What happened |
|---|---|---|
| | | |

### Departures from the plan

-

## Follow-ups

- [ ] `project.ps1` run on Windows: `help`, `flash`, `deploy`
- [ ] `make deploy HOST=` tried against a take-home backend
