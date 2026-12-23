---
title: "💻 Code Repositories"
weight: 11
bookCollapseSection: true
---

# Code Repositories

All Deevnet projects are hosted on GitHub: [github.com/deevnet](https://github.com/deevnet)

The tenants that live in Deevnet for good have repositories of their own: see [Tenants](tenants/).

<div class="section-cards">
  <a class="section-card" href="https://github.com/deevnet/ansible-collection-deevnet.builder">
    <h3>deevnet.builder</h3>
    <p>Ansible collection for workstations, artifact servers, PXE boot.</p>
  </a>
  <a class="section-card" href="https://github.com/deevnet/ansible-collection-deevnet.mgmt">
    <h3>deevnet.mgmt</h3>
    <p>Management plane and centralized services.</p>
  </a>
  <a class="section-card" href="https://github.com/deevnet/ansible-collection-deevnet.net">
    <h3>deevnet.net</h3>
    <p>Network-focused Ansible collection (OPNsense, Omada).</p>
  </a>
  <a class="section-card" href="https://github.com/deevnet/ansible-inventory-deevnet.mobile">
    <h3>ansible-inventory.mobile</h3>
    <p>The mobile site's inventory. Each site has its own; the home site's is private.</p>
  </a>
  <a class="section-card" href="https://github.com/deevnet/deevnet-provisioning-api">
    <h3>provisioning-api</h3>
    <p>The Deevnet API: the service tenants build themselves through.</p>
  </a>
  <a class="section-card" href="https://github.com/deevnet/terraform-provider-deevnet">
    <h3>terraform-provider</h3>
    <p>The <code>deevnet/deevnet</code> Terraform provider.</p>
  </a>
  <a class="section-card" href="https://github.com/deevnet/deevnet-image-factory">
    <h3>image-factory</h3>
    <p>Packer builds for Raspberry Pi and Proxmox templates.</p>
  </a>
  <a class="section-card" href="https://github.com/deevnet/deevnet-tenant-fabric">
    <h3>tenant-fabric</h3>
    <p>The tenant fabric, the reusable tenant module, and the index registry. Substrate side — tenants themselves live elsewhere.</p>
  </a>
  <a class="section-card" href="https://github.com/deevnet/deevnet-tenant-tdemo">
    <h3>tenant-tdemo</h3>
    <p>The <code>tdemo</code> tenant as Terraform — the demonstration tenant built from the tenant factory's reference implementation.</p>
  </a>
  <a class="section-card" href="https://github.com/deevnet/deevnet-container-image-factory">
    <h3>container-image-factory</h3>
    <p>Container images built from source for software the substrate runs but does not write.</p>
  </a>
  <a class="section-card" href="https://github.com/deevnet/deevnet-log-bridge">
    <h3>log-bridge</h3>
    <p>Carries edge devices' log messages from the MQTT broker into each tenant's log store.</p>
  </a>
  <a class="section-card" href="https://github.com/deevnet/deevnet-filesync">
    <h3>filesync</h3>
    <p>Local-first file sync under its owner's control. A prototype, with docs of its own.</p>
  </a>
  <a class="section-card" href="https://github.com/deevnet/.github">
    <h3>.github</h3>
    <p>The organization's profile and the secret scan every repository runs.</p>
  </a>
  <a class="section-card" href="https://github.com/deevnet/deevnet-docs">
    <h3>deevnet-docs</h3>
    <p>This documentation site.</p>
  </a>
</div>

---

## Repository Layout

```
dvnt/
├── ansible-collection-deevnet.builder/
├── ansible-collection-deevnet.mgmt/
├── ansible-collection-deevnet.net/
├── ansible-inventory-deevnet.mobile/   the mobile site's inventory
├── ansible-inventory-deevnet.home/     the home site's inventory (private)
├── deevnet-image-factory/
├── deevnet-container-image-factory/
├── deevnet-provisioning-api/
├── terraform-provider-deevnet/
├── deevnet-log-bridge/
├── deevnet-tenant-fabric/
├── deevnet-tenant-tdemo/           the demo tenant
├── deevnet-filesync/
└── deevnet-docs/
```

The API and the provider publish their own documentation:
[Deevnet API](https://deevnet.github.io/deevnet-provisioning-api/) and
[Deevnet Terraform Provider](https://deevnet.github.io/terraform-provider-deevnet/).

All repositories are designed to be cloned into a common parent directory (typically `~/dvnt/` or `/srv/dvnt/`).

### Tenants get their own repositories

A tenant is **not** a directory inside a substrate repo. Each one lives in a repository of its
own, under whatever name it chooses, often under `infra/` beside the project's firmware and app,
and that is the tenant: its network, its workloads and its DNS records are declared there and
rebuilt from there
([ADR-0006](/docs/architecture/decisions/tenant-model/0006-tenant-code-boundary/)).

The split is what makes the tenant contract real rather than aspirational — a tenant's recurring
lifecycle touches no substrate repository at all. New tenants are created by copying
`examples/tenant/` **out of** the tenant factory, never by copying a live tenant.

---

## Getting Started

```bash
# Clone all repositories
mkdir -p ~/dvnt && cd ~/dvnt
git clone git@github.com:deevnet/ansible-collection-deevnet.builder.git
git clone git@github.com:deevnet/ansible-collection-deevnet.mgmt.git
git clone git@github.com:deevnet/ansible-collection-deevnet.net.git
git clone git@github.com:deevnet/ansible-inventory-deevnet.mobile.git
git clone git@github.com:deevnet/deevnet-image-factory.git
git clone git@github.com:deevnet/deevnet-container-image-factory.git
git clone git@github.com:deevnet/deevnet-provisioning-api.git
git clone git@github.com:deevnet/terraform-provider-deevnet.git
git clone git@github.com:deevnet/deevnet-log-bridge.git
git clone git@github.com:deevnet/deevnet-tenant-fabric.git
git clone git@github.com:deevnet/deevnet-tenant-tdemo.git
git clone git@github.com:deevnet/deevnet-docs.git
```

---

## Standards Authority

`deevnet-docs` is authoritative — if a project conflicts with standards defined here, standards win.

Other repos may include it as a git submodule at `docs/deevnet/`.
