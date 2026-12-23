---
title: "2026-12 NIST CSF 2.0 Baseline"
weight: -20261217
---

# Review: NIST CSF 2.0 Baseline, December 2026

| | |
|---|---|
| **Date** | 2026-12-17 |
| **Scope** | The Mobile Factory: substrate, network, tenants' platform services, and the policies and records that govern them |
| **Criteria** | The 106 subcategory outcomes of the [NIST Cybersecurity Framework 2.0](https://www.nist.gov/cyberframework/csf-20-profiles), scored for current state in NIST's Organizational Profile template |
| **Method** | A read of the Policies & Procedures, the Standards, the risk register, and the change, incident and decision records they cite, with a spot check of runbooks and the Software Catalog. The records, not the code, are the evidence: an outcome counts as met when a policy says what must be true and a record shows it in production. Not every page of the site was read, so an outcome scored low may have evidence the review missed |
| **Status** | Baseline. It stands for the end of 2026 and is re-scored through 2027 (below). Its findings are inputs; each one acted on closes through an ADR or a change record |
| **Workbook** | [The Organizational Profile](deevnet-csf-2-0-profile-2026-12.xlsx), with policies, practices, roles, references and evidence for every outcome. The Target columns are left for the owner |

---

## Summary

**The NIST Cybersecurity Framework is a common yardstick for how well an organization manages
cybersecurity risk.** NIST, the U.S. National Institute of Standards and Technology, published
version 2.0 of the framework (CSF 2.0) in February 2024. It describes outcomes rather than
controls: 106 of them, in 22 categories under six functions, Govern, Identify, Protect, Detect,
Respond and Recover, of which Govern is new in 2.0. It is voluntary and written for organizations
of any size, which is what makes it fit one this small. An organization records where it stands in
an [Organizational Profile](https://www.nist.gov/cyberframework/csf-20-profiles): a Current Profile for today, and a Target Profile for where it
means to be.

**For Deevnet, the profile is an outside check on its own policies.** Deevnet's policies say what it
has decided must be true; the framework says what a well-run organization is expected to cover, and
so shows where Deevnet has not looked. Scoring the same profile again through 2027 turns "more
secure" into something measured.

**Deevnet meets about half the CSF 2.0 outcomes in full or largely, and is weakest at detection.**
Of 105 outcomes in scope, 28 are achieved, 27 largely achieved, 45 partially achieved and 5 not
achieved, an average of 1.74 on a scale of 0 to 3. One outcome, HR practices (GV.RR-04), is out of
scope: Deevnet has no staff.

**Governance through records is the strongest habit.** Every design is an ADR, every significant
change a change record and every outage an incident record, linked both ways
([Traceability](/docs/policies/risk-management/traceability/)), and every known risk has a
treatment and an owning record in the [risk register](/docs/policies/risk-management/risk-register/).
That carries Govern's risk-management outcomes (GV.RM), changes and exceptions (ID.RA-07) and
improvement from operations (ID.IM-03).

**Assets and configuration are known because they are code.** Inventory, the image factories, the
[Software Catalog](/docs/platforms/software-catalog/) and the
[Hardware Register](/docs/platforms/hardware/register/) are the asset record, and `make discover`
checks them against what runs. Identify scores highest of the six functions.

**Detection is the gap.** The substrate's only alerting is a banner at login on the Builder; its
logs and the network devices' stay on each host; nothing watches the network for hostile traffic.
Detect scores 0.82, half the next lowest function.

**The rest is partial for a reason the framework does not see: one operator.** Outcomes written for
an organization with staff, suppliers under contract and stakeholders to notify (awareness
training, escalation, supplier incident planning, public recovery updates) score low and matter
little at this scale. They are kept in the profile with Low priority, so the score reads honestly,
and are not where 2027's effort should go.

## Baseline

**The baseline is the score of every in-scope outcome on 2026-12-17.** Each outcome is scored on
four levels:

| Status | Score | Means |
|---|---|---|
| **Achieved** | 3 | A policy or standard says what must be true, and records show it in production |
| **Largely achieved** | 2 | In production, with a named gap or a part still in progress |
| **Partially achieved** | 1 | Done in practice or in part, without a policy behind it, or covering only part of the outcome |
| **Not achieved** | 0 | Nothing in place |

A function's score is the average of its outcomes' scores, each counted once whatever its
priority.

**Each function's gauge shows its outcomes by status and its score.** The bar runs green
(achieved, then largely achieved, lighter), amber (partially) and red (not achieved). The score is
**green** from 2.0, **amber** from 1.0 and **red** below 1.0.

{{< csf-gauge assessment="2026-12" >}}

## Findings

**Eleven findings cover the outcomes where a modest piece of work would raise the score.** Each
names the outcomes it moves. Findings are listed by function, not by priority.

### F1 Substrate alerts reach only the Builder

**A substrate problem is seen only when the operator next logs in to the Builder.** The
[health watcher](/docs/runbook/substrate/recovery/health-watcher/) checks every five minutes, but
its banner is the substrate's only alerting. Tenants already get push alerts through ntfy
([CHG-0071](/docs/changes/2026/0071-tenant-alerting/)).

- **Outcomes:** DE.AE-06, DE.CM-01, DE.CM-09
- **Recommendation:** send the health watcher's and update watcher's findings to the operator by
  push, on the ntfy service the tenants already use

### F2 Substrate and network logs stay on each host

**The central log store is for tenants only, by design.**
[ADR-0027](/docs/architecture/decisions/platform-services/0027-tenant-log-store/) narrowed the
store to tenant scope, so the hypervisors', service VMs', core router's and controller's logs stay
on each device. OpenBao writes an audit log of every request, but nothing reads it.

- **Outcomes:** PR.PS-04, DE.AE-03, DE.CM-03
- **Recommendation:** decide, in an ADR, where substrate logs go (a substrate partition of the same
  store, or a store of their own) and which events, OpenBao's audit log first, are reviewed or
  alerted on

### F3 Nothing watches the network for hostile traffic

**The core router enforces the zone policy, but nothing inspects what crosses it.** There is no
intrusion detection or flow record.

- **Outcomes:** DE.CM-01, DE.AE-02, DE.AE-07
- **Recommendation:** evaluate the router's own intrusion detection once the replacement router
  ([CHG-0122](/docs/changes/2026/0122-core-router-f12/)) is in service and its headroom is measured,
  starting with the guest and IoT segments

### F4 No vulnerability scanning of images or dependencies

**Advisories are watched, but what Deevnet builds is not scanned.** The update watcher matches
upstream advisories against running versions
([CHG-0103](/docs/changes/2026/0103-upstream-watch/)); container images and Go modules are not
scanned before release, and CI runs syntax checks only. Risk register R-07 tracks this.

- **Outcomes:** ID.RA-01, PR.PS-06, ID.RA-09
- **Recommendation:** add image and dependency scanning to the release targets and to CI, failing on
  a known critical finding

### F5 Governance is practiced more than it is written

**The risk process is followed, but its tolerances, its review and its measures are not written
down.** Risk appetite shows only in individual acceptances; policies have no review date; nothing
measures security performance (time to patch, open risks, time to restore).

- **Outcomes:** GV.RM-02, GV.PO-02, GV.OV-01, GV.OV-03
- **Recommendation:** a short risk appetite statement on the Risk Management page (tolerable
  downtime and data loss per service class), a yearly policy review beside the hardware register's,
  and three or four measures drawn from the records already kept

### F6 Dependencies and suppliers are known but not listed

**What Deevnet depends on outside itself (the ISP, GitHub, upstream registries, time sources) is
known in practice and listed nowhere.** The Software Catalog names each item's upstream but not how
critical it is.

- **Outcomes:** GV.OC-04, GV.OC-05, ID.AM-04, ID.AM-05, GV.SC-04, GV.SC-07
- **Recommendation:** a criticality column in the Software Catalog, and a short list of external
  services with what breaks without each

### F7 Obligations are not stated

**No page says which legal, regulatory or contractual obligations apply.** Licences are weighed
when software is chosen; the ISP's terms and any personal data a tenant handles are not
considered.

- **Outcomes:** GV.OC-03
- **Recommendation:** a paragraph stating what applies and what does not, reviewed with the
  policies

### F8 Operator authentication is single-factor

**The operator reaches the substrate with an SSH key and nothing else, and Ansible does not check
host keys.** The identity directory and operator SSH certificates
([ADR-0025](/docs/architecture/decisions/platform-services/0025-identity-directory/)) are proposed;
R-17 accepts the host-key risk until they are built.

- **Outcomes:** PR.AA-01, PR.AA-03
- **Recommendation:** take ADR-0025 forward, with a second factor for the operator, and turn host
  key checking on against the recorded host keys
  ([CHG-0099](/docs/changes/2026/0099-host-keys-in-git/))

### F9 Backups have one copy, on site

**The encrypted backup has one drive, travelling with the kit it backs up.** The second drive
in [CHG-0039](/docs/changes/2026/0039-backup-to-an-attached-ssd/) is outstanding, and there is no
off-site copy.

- **Outcomes:** PR.DS-11
- **Recommendation:** finish CHG-0039's second drive and keep it apart from the kit; consider the
  home site as the off-site copy once it is built

### F10 Incidents have status but no severity

**Incident records track progress well but do not grade how bad an incident is, and tenants are
told informally.**

- **Outcomes:** RS.MA-03, RS.MA-04, RS.CO-02
- **Recommendation:** a three-level severity in the incident template, and a line on when and how
  affected tenants are told

### F11 No threat model

**Threats are weighed design by design, in ADR consequences and reviews, never all together.**

- **Outcomes:** ID.RA-02, ID.RA-03
- **Recommendation:** a one-page threat model for the substrate (who might attack it, from which
  segment, for what), refreshed with the yearly policy review

### D1 Vulnerability Management reads behind practice

**The [Vulnerability Management](/docs/policies/risk-management/vulnerability-management/) page
still marks advisory tracking as planned, and R-07 says advisories are followed by hand.** The
update watcher has read advisories against the catalog every day since
[CHG-0082](/docs/changes/2026/0082-update-watcher/) and CHG-0103, as
[Discovery](/docs/policies/lifecycle-management/discovery/) says. This review scores what runs.

- **Recommendation:** bring the page and R-07 up to date; R-07 narrows to scanning (F4)

## Through 2027

**The profile is re-scored each quarter in 2027, against this baseline, in a copy of the same
workbook.** Each re-score is a review of its own, short, citing what moved since the last, and adds
its counts to `data/csf_profile.yaml`, so the same gauges draw it beside this one. Like every
review, this one is not rewritten.

| Re-score | Due |
|---|---|
| Q1 | 2027-03-31 |
| Q2 | 2027-06-30 |
| Q3 | 2027-09-30 |
| End of year | 2027-12-31 |

**The targets are the owner's to set.** A proposal to start from, aimed at the findings rather than
the whole framework:

- **No High-priority outcome below Largely achieved**, and none of Medium priority Not achieved
- **Detect at 1.5 or more** (F1 to F3), the largest single gain
- **Govern at 2.0 or more** (F5 to F7), which is mostly writing down what is already practiced
- **Overall at 2.1 or more**, up from 1.74

## Outcomes

### Govern (GV)

| Outcome | Priority | Status | Today | Evidence |
|---|---|---|---|---|
| **GV.OC** The circumstances - mission, stakeholder expectations, dependencies, and legal, regulatory, and contractual requirements - surrounding the organization's cybersecurity risk management decisions are understood | | | | |
| **GV.OC-01** The organizational mission is understood and informs cybersecurity risk management | Medium | Achieved | Mission (a reproducible, rebuildable lab platform for tenant IoT backends) is used explicitly when accepting risks (e.g. R-05 no redundancy). | Risk Register R-05, R-06 acceptance rationale |
| **GV.OC-02** Internal and external stakeholders are understood, and their needs and expectations regarding cybersecurity risk management are understood and considered | Medium | Largely achieved | Tenant needs captured in ADRs and tenant runbooks (getting started, setup bundle). No formal stakeholder register. Stakeholders are few (owner, tenants), so informal is proportionate. *Gap: No record of what each tenant expects of the platform (availability, data handling).* | [ADR-0006](/docs/architecture/decisions/tenant-model/0006-tenant-code-boundary/), [ADR-0010](/docs/architecture/decisions/tenant-model/0010-tenants-consume-platform-services/), [ADR-0011](/docs/architecture/decisions/edge-devices/0011-edge-devices-application-owned/), [ADR-0015](/docs/architecture/decisions/tenant-model/0015-tenant-onboarding-through-api/); [CHG-0115](/docs/changes/2026/0115-tenant-setup-bundle/) tenant setup bundle |
| **GV.OC-03** Legal, regulatory, and contractual requirements regarding cybersecurity - including privacy and civil liberties obligations - are understood and managed | Low | Partially achieved | Licence checked when selecting software; MinIO replaced after upstream archive (R-02). Privacy/regulatory obligations not assessed. *Gap: No statement of which legal, regulatory or contractual obligations apply.* | [ADR-0022](/docs/architecture/decisions/platform-services/0022-central-logging/) licence comparison; [ADR-0026](/docs/architecture/decisions/platform-services/0026-object-storage/); [CHG-0068](/docs/changes/2026/0068-object-store-vm/) |
| **GV.OC-04** Critical objectives, capabilities, and services that stakeholders depend on or expect from the organization are understood and communicated | Medium | Largely achieved | Critical services identified (core router, Deevnet API, OpenBao, state store); health watcher checks them every 5 minutes. *Gap: No service tiering or recovery time objective per service.* | [ADR-0010](/docs/architecture/decisions/tenant-model/0010-tenants-consume-platform-services/); [CHG-0086](/docs/changes/2026/0086-health-watcher/) health watcher |
| **GV.OC-05** Outcomes, capabilities, and services that the organization depends on are understood and communicated | Medium | Partially achieved | Dependencies known in practice (AT&T uplink, GitHub, upstream releases, Builder as rebuild source); rebuild-from-Builder means internet is not needed to rebuild. *Gap: No single list of external dependencies with the impact of losing each.* | [CHG-0102](/docs/changes/2026/0102-home-site-link/) site link; R-06 (Builder single node) |
| **GV.RM** The organization's priorities, constraints, risk tolerance and appetite statements, and assumptions are established, communicated, and used to support operational risk decisions | | | | |
| **GV.RM-01** Risk management objectives are established and agreed to by organizational stakeholders | High | Achieved | Objectives applied consistently; 'accepting silently is not' is enforced through register entries. | Risk Register |
| **GV.RM-02** Risk appetite and risk tolerance statements are established, communicated, and maintained | Medium | Partially achieved | Tolerance shows up in specific acceptances (R-05, R-06, R-13, R-14, R-16, R-17) with 'brought forward if…' triggers. *Gap: No written risk appetite or tolerance statement.* | Risk Register accepted entries |
| **GV.RM-03** Cybersecurity risk management activities and outcomes are included in enterprise risk management processes | High | Achieved | Register entries are closed in the same commit as the treating record. | R-03 closed by [CHG-0030](/docs/changes/2026/0030-state-store-tls/); R-10 by [CHG-0026](/docs/changes/2026/0026-build-secrets/); R-11 by [CHG-0033](/docs/changes/2026/0033-deevnet-pki/) |
| **GV.RM-04** Strategic direction that describes appropriate risk response options is established and communicated | Medium | Achieved | Each register entry carries its treatment and owning record. | Risk Register |
| **GV.RM-05** Lines of communication across the organization are established for cybersecurity risks, including risks from suppliers and other third parties | Low | Achieved | Single operator; tenants informed via tenant runbooks and setup bundle. ntfy used for tenant alerting. Proportionate at current scale. | [CHG-0071](/docs/changes/2026/0071-tenant-alerting/) tenant alerting (ntfy) |
| **GV.RM-06** A standardized method for calculating, documenting, categorizing, and prioritizing cybersecurity risks is established and communicated | Medium | Largely achieved | Register uses a consistent L/M/H method; vulnerability severity table is marked Planned. *Gap: Severity response targets in Vulnerability Management are still marked Planned.* | Risk Register |
| **GV.RM-07** Strategic opportunities (i.e., positive risks) are characterized and are included in organizational cybersecurity risk discussions | Low | Partially achieved | New capabilities go through proposals and roadmap items. | Proposals under /docs/architecture/proposals/ |
| **GV.RR** Cybersecurity roles, responsibilities, and authorities to foster accountability, performance assessment, and continuous improvement are established and communicated | | | | |
| **GV.RR-01** Organizational leadership is responsible and accountable for cybersecurity risk and fosters a culture that is risk-aware, ethical, and continually improving | Medium | Achieved | Owner accepts ADRs, approves CHG records, accepts risks. | ADR 'Accepted … by the operator' lines |
| **GV.RR-02** Roles, responsibilities, and authorities related to cybersecurity risk management are established, communicated, understood, and enforced | Medium | Largely achieved | Service identities have defined scope (read-only watcher key pinned to one command; Packer/Terraform read-only OpenBao identity). *Gap: The AI assistant's (Claude Code) role and limits are practiced but not written down.* | [CHG-0082](/docs/changes/2026/0082-update-watcher/), [CHG-0086](/docs/changes/2026/0086-health-watcher/), [CHG-0026](/docs/changes/2026/0026-build-secrets/) |
| **GV.RR-03** Adequate resources are allocated commensurate with the cybersecurity risk strategy, roles, responsibilities, and policies | Low | Partially achieved | Spend prioritised from risk register (e.g. R-18 UPS replacement, F12 router). | R-18, R-19; [CHG-0122](/docs/changes/2026/0122-core-router-f12/) |
| **GV.RR-04** Cybersecurity is included in human resources practices | — | Out of scope | Not applicable: no employees or HR function. | |
| **GV.PO** Organizational cybersecurity policy is established, communicated, and enforced | | | | |
| **GV.PO-01** Policy for managing cybersecurity risks is established based on organizational context, cybersecurity strategy, and priorities and is communicated and enforced | High | Achieved | Policies are derived from the architecture and incidents, stated as practice. |  |
| **GV.PO-02** Policy for managing cybersecurity risks is reviewed, updated, communicated, and enforced to reflect changes in requirements, threats, technology, and organizational mission | Medium | Largely achieved | Policies are updated when incidents or changes show a gap (e.g. exposed credentials, hardware service life). *Gap: No scheduled policy review (the hardware register has a yearly one; policies do not).* | deevnet-docs PR history |
| **GV.OV** Results of organization-wide cybersecurity risk management activities and performance are used to inform, improve, and adjust the risk management strategy | | | | |
| **GV.OV-01** Cybersecurity risk management strategy outcomes are reviewed to inform and adjust strategy and direction | Medium | Partially achieved | Event-driven review; no periodic strategy review. |  |
| **GV.OV-02** The cybersecurity risk management strategy is reviewed and adjusted to ensure coverage of organizational requirements and risks | Medium | Partially achieved | Ad-hoc architecture reviews (rebuild & access, tenant PKI) drove changes. | 2026-10 Rebuild and Access review; 2026-10 Tenant PKI review |
| **GV.OV-03** Organizational cybersecurity risk management performance is evaluated and reviewed for adjustments needed | Low | Partially achieved | Delivery measured; security performance metrics (patch latency, open risks, MTTR) not tracked. *Gap: No security performance measures.* | Update scoreboard ([CHG-0087](/docs/changes/2026/0087-update-scoreboard/)) |
| **GV.SC** Cyber supply chain risk management processes are identified, established, managed, monitored, and improved by organizational stakeholders | | | | |
| **GV.SC-01** A cybersecurity supply chain risk management program, strategy, objectives, policies, and processes are established and agreed to by organizational stakeholders | Low | Partially achieved | No standalone C-SCRM strategy. |  |
| **GV.SC-02** Cybersecurity roles and responsibilities for suppliers, customers, and partners are established, communicated, and coordinated internally and externally | Low | Partially achieved | Supplier roles not defined (vendors are consumer/OSS). | [ADR-0011](/docs/architecture/decisions/edge-devices/0011-edge-devices-application-owned/) |
| **GV.SC-03** Cybersecurity supply chain risk management is integrated into cybersecurity and enterprise risk management, risk assessment, and improvement processes | Low | Partially achieved | Upstream watched by the update watcher; abandoned upstream treated as risk (R-02). | R-02, [CHG-0068](/docs/changes/2026/0068-object-store-vm/), [CHG-0103](/docs/changes/2026/0103-upstream-watch/) |
| **GV.SC-04** Suppliers are known and prioritized by criticality | Medium | Largely achieved | Suppliers known implicitly via catalog (OPNsense, Proxmox, Fedora, TP-Link Omada, OpenBao, VictoriaMetrics, etc.); not ranked by criticality. *Gap: The Software Catalog does not rank items by criticality.* | Software Catalog |
| **GV.SC-05** Requirements to address cybersecurity risks in supply chains are established, prioritized, and integrated into contracts and other types of agreements with suppliers and other relevant third parties | Low | Partially achieved | Requirements are technical (features, support life) rather than security requirements on suppliers. | Hardware/Software evaluation records |
| **GV.SC-06** Planning and due diligence are performed to reduce risks before entering into formal supplier or other third-party relationships | Medium | Largely achieved | Hardware evaluated (e.g. F12 router load test before return deadline); software release lines evaluated before upgrade. *Gap: Items in service before the evaluation policy are 'Not yet evaluated'.* | [CHG-0122](/docs/changes/2026/0122-core-router-f12/) (F12 evaluation); [ADR-0022](/docs/architecture/decisions/platform-services/0022-central-logging/), [ADR-0026](/docs/architecture/decisions/platform-services/0026-object-storage/) selections |
| **GV.SC-07** The risks posed by a supplier, their products and services, and other third parties are understood, recorded, prioritized, assessed, responded to, and monitored over the course of the relationship | Medium | Largely achieved | Update watcher reports new releases, advisories and lines within 6 months of EOL; unmaintained upstream raised as risk. *Gap: Switch firmware and BIOS are hand-checked; Pi, take-home and tooling items have no sources recorded.* | [CHG-0082](/docs/changes/2026/0082-update-watcher/), [CHG-0103](/docs/changes/2026/0103-upstream-watch/); R-02 |
| **GV.SC-08** Relevant suppliers and other third parties are included in incident planning, response, and recovery activities | Low | Not achieved | Suppliers not part of incident planning (consumer/OSS vendors; no support contracts). Not pursued: low value at current scale. |  |
| **GV.SC-09** Supply chain security practices are integrated into cybersecurity and enterprise risk management programs, and their performance is monitored throughout the technology product and service life cycle | Low | Partially achieved | Pinned versions, staged tagged artifacts, Builder holds mirrored copies. |  |
| **GV.SC-10** Cybersecurity supply chain risk management plans include provisions for activities that occur after the conclusion of a partnership or service agreement | Low | Partially achieved | Retirements recorded (Mosquitto, MinIO). | [CHG-0017](/docs/changes/2026/0017-retire-mosquitto/), [CHG-0068](/docs/changes/2026/0068-object-store-vm/) |

### Identify (ID)

| Outcome | Priority | Status | Today | Evidence |
|---|---|---|---|---|
| **ID.AM** Assets (e.g., data, hardware, software, systems, facilities, services, people) that enable the organization to achieve business purposes are identified and managed consistent with their relative importance to organizational objectives and the organization's risk strategy | | | | |
| **ID.AM-01** Inventories of hardware managed by the organization are maintained | High | Achieved | Hardware Register, microSD and USB registries; hardware discovery reads drive wear automatically. | Hardware Register; microSD/USB registries; [CHG-0114](/docs/changes/2026/0114-hardware-discovery/) hardware discovery |
| **ID.AM-02** Inventories of software, services, and systems managed by the organization are maintained | High | Achieved | Versions pinned in Packer templates, container image factory, Ansible roles; make discover compares running vs catalog. | Software Catalog; make discover reports |
| **ID.AM-03** Representations of the organization's authorized network communication and internal and external network data flows are maintained | High | Achieved | Zone policy applied from inventory, default deny; drift report lists undeclared DHCP/DNS entries. | [CHG-0007](/docs/changes/2026/0007-core-router-zone-policy/) zone policy; Reconciliation drift section |
| **ID.AM-04** Inventories of services provided by suppliers are maintained | Low | Partially achieved | External services (GitHub, ISP, upstream registries) known but not inventoried as a list. *Gap: External services are not listed in the catalog.* |  |
| **ID.AM-05** Assets are prioritized based on classification, criticality, resources, and impact on the mission | Medium | Partially achieved | Criticality implicit (core router, API, OpenBao, state store); no formal classification. |  |
| **ID.AM-07** Inventories of data and corresponding metadata for designated data types are maintained | Medium | Partially achieved | Key data stores known (API registry DB, tenant state bucket, OpenBao, inventory vault, router/controller configs); no data inventory with classification. | [ADR-0014](/docs/architecture/decisions/tenant-model/0014-tenant-state-durability/); [CHG-0039](/docs/changes/2026/0039-backup-to-an-attached-ssd/); [CHG-0062](/docs/changes/2026/0062-device-backups-after-change/) |
| **ID.AM-08** Systems, hardware, software, services, and data are managed throughout their life cycles | High | Achieved | Everything enters and leaves through change records; tenant removal leaves nothing behind. | [CHG-0017](/docs/changes/2026/0017-retire-mosquitto/), [CHG-0065](/docs/changes/2026/0065-tenant-removal-leftovers/) tenant removal, [CHG-0088](/docs/changes/2026/0088-builder-vms-inactive/) |
| **ID.RA** The cybersecurity risk to the organization, assets, and individuals is understood by the organization | | | | |
| **ID.RA-01** Vulnerabilities in assets are identified, validated, and recorded | High | Largely achieved | Update watcher checks advisories against what runs daily; patch tools surface advisories. No vulnerability scanning of images/hosts. *Gap: No image or dependency scanning (R-07).* | [CHG-0082](/docs/changes/2026/0082-update-watcher/), [CHG-0103](/docs/changes/2026/0103-upstream-watch/) upstream watch; patch MCP tools ([CHG-0089](/docs/changes/2026/0089-patch-tools-for-claude/)) |
| **ID.RA-02** Cyber threat intelligence is received from information sharing forums and sources | Medium | Partially achieved | Vendor advisories watched automatically where a feed exists; hand-read otherwise. No threat-intel feed (e.g. CISA KEV). | [CHG-0103](/docs/changes/2026/0103-upstream-watch/) |
| **ID.RA-03** Internal and external threats to the organization are identified and recorded | Medium | Partially achieved | Threats considered per design (tenant isolation, exposed credentials, impersonation); no threat model document. *Gap: No threat model.* | Tenant PKI review; R-14, R-16, R-17 |
| **ID.RA-04** Potential impacts and likelihoods of threats exploiting vulnerabilities are identified and recorded | Medium | Achieved | Applied to every register entry. | Risk Register |
| **ID.RA-05** Threats, vulnerabilities, likelihoods, and impacts are used to understand inherent risk and inform risk response prioritization | Medium | Achieved | Prioritisation uses reachability by segment. |  |
| **ID.RA-06** Risk responses are chosen, prioritized, planned, tracked, and communicated | Medium | Achieved | Tracked via register status and owning record. | Risk Register; Security Hardening roadmap |
| **ID.RA-07** Changes and exceptions are managed, assessed for risk impact, recorded, and tracked | High | Achieved | Disruptive and hand changes get a CHG record before running; index kept current. | [CHG-0001](/docs/changes/2026/0001-flat-network-to-vlans/)..0123 |
| **ID.RA-08** Processes for receiving, analyzing, and responding to vulnerability disclosures are established | Low | Partially achieved | No disclosure intake (no public services). Upstream disclosures consumed via advisories. *Gap: No vulnerability disclosure policy (SECURITY.md) on the public repositories.* |  |
| **ID.RA-09** The authenticity and integrity of hardware and software are assessed prior to acquisition and use | Medium | Largely achieved | Checksums verified for installers/images (sha256sum -c); pinned container tags; Builder mirrors artifacts. *Gap: No rule that every artifact's signature or checksum is verified.* | [CHG-0106](/docs/changes/2026/0106-tenant-downloads-guard/); [CHG-0122](/docs/changes/2026/0122-core-router-f12/) Step 2 (installer verified) |
| **ID.RA-10** Critical suppliers are assessed prior to acquisition | Medium | Largely achieved | Evaluations recorded per item. *Gap: Items in service before the evaluation policy are 'Not yet evaluated'.* | Evaluations; [CHG-0122](/docs/changes/2026/0122-core-router-f12/) |
| **ID.IM** Improvements to organizational cybersecurity risk management processes, procedures and activities are identified across all CSF Functions | | | | |
| **ID.IM-01** Improvements are identified from evaluations | Medium | Achieved | Review findings tracked to changes. | 2026-10 Rebuild and Access review -> [CHG-0035](/docs/changes/2026/0035-exposed-credentials/) etc. |
| **ID.IM-02** Improvements are identified from security tests and exercises, including those done in coordination with suppliers and relevant third parties | Medium | Largely achieved | Restore rehearsals for router, controller and backups; hands-free reinstall drill. Scheduled full-site rebuild not yet run. *Gap: The scheduled full-site rebuild has not been run yet.* | [CHG-0061](/docs/changes/2026/0061-core-router-restore-rehearsal/), [CHG-0062](/docs/changes/2026/0062-device-backups-after-change/), [CHG-0108](/docs/changes/2026/0108-restore-one-part/), [CHG-0110](/docs/changes/2026/0110-hypervisors-hands-free/) |
| **ID.IM-03** Improvements are identified from execution of operational processes, procedures, and activities | High | Achieved | Follow-ups from changes become new records. | CHG records' follow-ups |
| **ID.IM-04** Incident response plans and other cybersecurity plans that affect operations are established, communicated, maintained, and improved | Medium | Achieved | Runbooks updated from incidents; recovery runbooks per device. | [INC-0001](/docs/incidents/2026/0001-firewall-policy-deletion/)..0008 |

### Protect (PR)

| Outcome | Priority | Status | Today | Evidence |
|---|---|---|---|---|
| **PR.AA** Access to physical and logical assets is limited to authorized users, services, and hardware and  managed commensurate with the assessed risk of unauthorized access | | | | |
| **PR.AA-01** Identities and credentials for authorized users, services, and hardware are managed by the organization | High | Largely achieved | Automation account by SSH key only; tenant credentials issued by the API; secrets in ansible-vault/OpenBao. *Gap: The identity directory ([ADR-0025](/docs/architecture/decisions/platform-services/0025-identity-directory/)) is still Proposed.* | [CHG-0016](/docs/changes/2026/0016-broker-accounts/), [CHG-0028](/docs/changes/2026/0028-tenant-workload-login/), [CHG-0067](/docs/changes/2026/0067-tenant-secrets/) |
| **PR.AA-02** Identities are proofed and bound to credentials based on the context of interactions | Low | Partially achieved | Single operator; tenants admitted by the operator in person (setup bundle). | [CHG-0115](/docs/changes/2026/0115-tenant-setup-bundle/) |
| **PR.AA-03** Users, services, and hardware are authenticated | High | Largely achieved | All services authenticate; broker TLS only. Ansible does not verify host keys (R-17, accepted). *Gap: No second factor for operator access; Ansible does not check host keys (R-17).* | [CHG-0029](/docs/changes/2026/0029-tenant-developer-network-keys/), [CHG-0030](/docs/changes/2026/0030-state-store-tls/), [CHG-0099](/docs/changes/2026/0099-host-keys-in-git/); R-17 |
| **PR.AA-04** Identity assertions are protected, conveyed, and verified | Medium | Largely achieved | Assertions via certificates under offline Root/Site CAs; tokens short-lived for builds. No revocation (R-14, accepted). *Gap: No revocation under the Deevnet CAs (R-14, accepted).* | [ADR-0031](/docs/architecture/decisions/substrate/0031-deevnet-pki/), [CHG-0033](/docs/changes/2026/0033-deevnet-pki/), [CHG-0047](/docs/changes/2026/0047-tenant-service-certificates/); R-14 |
| **PR.AA-05** Access permissions, entitlements, and authorizations are defined in a policy, managed, enforced, and reviewed, and incorporate the principles of least privilege and separation of duties | High | Largely achieved | Read-only watcher key pinned to one command; OpenBao read-only build identity; tenant tokens scoped to their zone/partition. *Gap: An operator session on the Builder reaches every substrate secret; per-operator roles wait on [ADR-0025](/docs/architecture/decisions/platform-services/0025-identity-directory/).* | [ADR-0001](/docs/architecture/decisions/tenant-networking/0001-tenant-network-fabric/), [CHG-0026](/docs/changes/2026/0026-build-secrets/), [CHG-0082](/docs/changes/2026/0082-update-watcher/), [CHG-0059](/docs/changes/2026/0059-cel-signing-role/) |
| **PR.AA-06** Physical access to assets is managed, monitored, and enforced commensurate with risk | Medium | Partially achieved | Physical custody of root key media documented; site equipment physically with the operator. No general physical access policy. Mobile kit: physical access is the operator's custody. *Gap: No physical access policy beyond key media custody.* | Root CA ceremony |
| **PR.AT** The organization's personnel are provided with cybersecurity awareness and training so that they can perform their cybersecurity-related tasks | | | | |
| **PR.AT-01** Personnel are provided with awareness and training so that they possess the knowledge and skills to perform general tasks with cybersecurity risks in mind | Low | Partially achieved | Runbooks, primers (cryptography/PKI) and tenant getting-started docs; tenant setup walkthrough. | [CHG-0115](/docs/changes/2026/0115-tenant-setup-bundle/) setup-walkthrough |
| **PR.AT-02** Individuals in specialized roles are provided with awareness and training so that they possess the knowledge and skills to perform relevant tasks with cybersecurity risks in mind | Low | Partially achieved | Operator is the specialist; runbooks encode procedures. |  |
| **PR.DS** Data are managed consistent with the organization's risk strategy to protect the confidentiality, integrity, and availability of information | | | | |
| **PR.DS-01** The confidentiality, integrity, and availability of data-at-rest are protected | High | Largely achieved | Secrets in ansible-vault/OpenBao; backups encrypted before reaching the drive. No documented at-rest encryption for VM disks; root CA key drives are LUKS2. *Gap: No at-rest encryption for VM disks.* | [CHG-0026](/docs/changes/2026/0026-build-secrets/), [CHG-0036](/docs/changes/2026/0036-openbao-keys-from-the-vault/), [CHG-0039](/docs/changes/2026/0039-backup-to-an-attached-ssd/), [CHG-0053](/docs/changes/2026/0053-openbao-shamir-seal/), [CHG-0064](/docs/changes/2026/0064-vault-rekey/) |
| **PR.DS-02** The confidentiality, integrity, and availability of data-in-transit are protected | High | Largely achieved | API, broker, logs, state store over TLS; artifact server still HTTP ([CHG-0041](/docs/changes/2026/0041-artifact-server-https/) Planned). *Gap: The artifact server is still HTTP ([CHG-0041](/docs/changes/2026/0041-artifact-server-https/) Planned).* | [CHG-0030](/docs/changes/2026/0030-state-store-tls/), [CHG-0046](/docs/changes/2026/0046-service-proxy/), [CHG-0047](/docs/changes/2026/0047-tenant-service-certificates/); [CHG-0041](/docs/changes/2026/0041-artifact-server-https/) planned |
| **PR.DS-10** The confidentiality, integrity, and availability of data-in-use are protected | Low | Partially achieved | Secrets fetched per run with short tokens. | [CHG-0026](/docs/changes/2026/0026-build-secrets/), [CHG-0037](/docs/changes/2026/0037-builds-off-openbao/) |
| **PR.DS-11** Backups of data are created, protected, maintained, and tested | High | Largely achieved | At-least-daily backup (checked hourly, taken when the newest is >24h old), age-encrypted to a public key, of API DB + tenant state to USB; router and Omada backed up after every change; restores rehearsed. Second drive outstanding. *Gap: One backup drive, travelling with the kit; no off-site copy ([CHG-0039](/docs/changes/2026/0039-backup-to-an-attached-ssd/) second drive outstanding).* | [CHG-0039](/docs/changes/2026/0039-backup-to-an-attached-ssd/) (In Progress), [CHG-0061](/docs/changes/2026/0061-core-router-restore-rehearsal/), [CHG-0062](/docs/changes/2026/0062-device-backups-after-change/), [CHG-0108](/docs/changes/2026/0108-restore-one-part/) |
| **PR.PS** The hardware, software (e.g., firmware, operating systems, applications), and services of physical and virtual platforms are managed consistent with the organization's risk strategy to protect their confidentiality, integrity, and availability | | | | |
| **PR.PS-01** Configuration management practices are established and applied | High | Achieved | Ansible/Packer/Terraform; drift detection (make discover); reconciliation with opt-in pruning. | Reconciliation roadmap; mgmt #157 |
| **PR.PS-02** Software is maintained, replaced, and removed commensurate with risk | High | Largely achieved | Update watcher + patch changes (OPNsense, Proxmox, Fedora, OpenBao, nginx). Some patches in progress ([CHG-0094](/docs/changes/2026/0094-patch-builder-service-vms/)). *Gap: The Fedora patch pass ([CHG-0094](/docs/changes/2026/0094-patch-builder-service-vms/)) is still in progress; no severity-based patch deadlines in force.* | [CHG-0081](/docs/changes/2026/0081-core-router-26-7-9/), 0095, 0096, 0104, 0109, 0112, 0113, 0120 |
| **PR.PS-03** Hardware is maintained, replaced, and removed commensurate with risk | Medium | Achieved | Register reads wear; due units get plans or register entries. | R-18, R-19; [CHG-0114](/docs/changes/2026/0114-hardware-discovery/) |
| **PR.PS-04** Log records are generated and made available for continuous monitoring | Medium | Partially achieved | Tenant logs centralised (VictoriaLogs); OpenBao audit log on its VM; substrate logs stay local (journald, OPNsense). Health watcher reads unit state. *Gap: Substrate and network device logs are not collected centrally.* | [CHG-0018](/docs/changes/2026/0018-central-log-store/), [CHG-0019](/docs/changes/2026/0019-log-store-tenant-scope/), [CHG-0105](/docs/changes/2026/0105-log-store-upgrade/) |
| **PR.PS-05** Installation and execution of unauthorized software are prevented | Low | Partially achieved | No allowlisting/application control on hosts; software arrives only via automation. |  |
| **PR.PS-06** Secure software development practices are integrated, and their performance is monitored throughout the software development life cycle | Medium | Largely achieved | Unit tests on API, provider, log bridge before tag; syntax checks in CI on every PR; no dependency scanning. *Gap: No dependency scanning; CI runs syntax checks only.* | GitHub Actions in each repo |
| **PR.IR** Security architectures are managed with the organization's risk strategy to protect asset confidentiality, integrity, and availability, and organizational resilience | | | | |
| **PR.IR-01** Networks and environments are protected from unauthorized logical access and usage | High | Achieved | Applied from inventory by the firewall role. | [CHG-0001](/docs/changes/2026/0001-flat-network-to-vlans/), [CHG-0007](/docs/changes/2026/0007-core-router-zone-policy/), [CHG-0023](/docs/changes/2026/0023-internet-means-internet/); [ADR-0001](/docs/architecture/decisions/tenant-networking/0001-tenant-network-fabric/) |
| **PR.IR-02** The organization's technology assets are protected from environmental threats | Medium | Partially achieved | UPS present at home (aged, R-18); mobile kit relies on operator handling. | R-18; [INC-0008](/docs/incidents/2026/0008-home-access-switch-failure/) |
| **PR.IR-03** Mechanisms are implemented to achieve resilience requirements in normal and adverse situations | Medium | Partially achieved | Hands-free rebuilds from the Builder; standby Builder VM; cold-spare switch and controller. | R-05, R-06; [CHG-0097](/docs/changes/2026/0097-standby-builder-vm-profile/), [CHG-0110](/docs/changes/2026/0110-hypervisors-hands-free/) |
| **PR.IR-04** Adequate resource capacity to ensure availability is maintained | Medium | Largely achieved | Capacity guards (ingest concurrency cap, downloads guard); VM profile watched. *Gap: Nothing alerts on substrate capacity (disk, memory); the health watcher checks liveness, not headroom.* | [CHG-0101](/docs/changes/2026/0101-vm-profile-verified-and-watched/), [CHG-0106](/docs/changes/2026/0106-tenant-downloads-guard/), [CHG-0107](/docs/changes/2026/0107-ingest-concurrency-cap/) |

### Detect (DE)

| Outcome | Priority | Status | Today | Evidence |
|---|---|---|---|---|
| **DE.CM** Assets are monitored to find anomalies, indicators of compromise, and other potentially adverse events | | | | |
| **DE.CM-01** Networks and network services are monitored to find potentially adverse events | Medium | Partially achieved | Health watcher checks hosts/services every 5 min; drift report finds undeclared DHCP/DNS. No IDS or flow monitoring. *Gap: No network security monitoring (IDS) on the core router.* | [CHG-0086](/docs/changes/2026/0086-health-watcher/); make discover |
| **DE.CM-02** The physical environment is monitored to find potentially adverse events | Low | Not achieved | No physical monitoring. |  |
| **DE.CM-03** Personnel activity and technology usage are monitored to find potentially adverse events | Low | Partially achieved | OpenBao writes a file audit log of every request (secrets HMAC'd); no review or alerting on it, and no other activity monitoring. *Gap: The OpenBao audit log is collected but not reviewed.* | [CHG-0036](/docs/changes/2026/0036-openbao-keys-from-the-vault/) (OpenBao audit device); 2026-10 Rebuild and Access review A4 |
| **DE.CM-06** External service provider activities and services are monitored to find potentially adverse events | Low | Not achieved | External services not monitored. |  |
| **DE.CM-09** Computing hardware and software, runtime environments, and their data are monitored to find potentially adverse events | Medium | Partially achieved | Failed systemd units, VM hardware drift and software versions are watched; no integrity monitoring (FIM) or malware detection. | [CHG-0086](/docs/changes/2026/0086-health-watcher/), [CHG-0101](/docs/changes/2026/0101-vm-profile-verified-and-watched/) |
| **DE.AE** Anomalies, indicators of compromise, and other potentially adverse events are analyzed to characterize the events and detect cybersecurity incidents | | | | |
| **DE.AE-02** Potentially adverse events are analyzed to better understand associated activities | Low | Partially achieved | Events analysed by the operator when a banner or failure appears. | INC records |
| **DE.AE-03** Information is correlated from multiple sources | Low | Not achieved | No correlation (substrate logs not centralised). |  |
| **DE.AE-04** The estimated impact and scope of adverse events are understood | Low | Partially achieved | Impact established during incident triage. | INC records |
| **DE.AE-06** Information on adverse events is provided to authorized staff and tools | Medium | Partially achieved | Health banner on the Builder login only; nothing reaches the operator away from the Builder. Tenants get ntfy alerts. *Gap: Substrate alerts are not pushed to the operator.* | [CHG-0071](/docs/changes/2026/0071-tenant-alerting/), [CHG-0086](/docs/changes/2026/0086-health-watcher/) |
| **DE.AE-07** Cyber threat intelligence and other contextual information are integrated into the analysis | Low | Not achieved | No threat intel in detection. |  |
| **DE.AE-08** Incidents are declared when adverse events meet the defined incident criteria | Medium | Achieved | Incidents declared and recorded. | [INC-0001](/docs/incidents/2026/0001-firewall-policy-deletion/)..0008 |

### Respond (RS)

| Outcome | Priority | Status | Today | Evidence |
|---|---|---|---|---|
| **RS.MA** Responses to detected cybersecurity incidents are managed | | | | |
| **RS.MA-01** The incident response plan is executed in coordination with relevant third parties once an incident is declared | Medium | Largely achieved | Executed during [INC-0001](/docs/incidents/2026/0001-firewall-policy-deletion/)..0008. *Gap: Response steps live in per-device recovery runbooks; no single response plan.* | INC records |
| **RS.MA-02** Incident reports are triaged and validated | Medium | Achieved | Each incident opens at Triage; impact and severity are established before investigating. |  |
| **RS.MA-03** Incidents are categorized and prioritized | Low | Partially achieved | Incidents are tracked by status and substatus, which say how far along they are, not how severe. *Gap: Incidents have no severity scale.* |  |
| **RS.MA-04** Incidents are escalated or elevated as needed | Low | Partially achieved | Single operator; escalation not applicable beyond tenants. |  |
| **RS.MA-05** The criteria for initiating incident recovery are applied | Low | Partially achieved | Recovery starts once the fault is contained or mitigated; the Mitigated substatus records service restored. *Gap: No written criteria for when recovery may begin.* |  |
| **RS.AN** Investigations are conducted to ensure effective response and support forensics and recovery activities | | | | |
| **RS.AN-03** Analysis is performed to establish what has taken place during an incident and the root cause of the incident | Medium | Achieved | Each incident record carries a timeline, root cause and contributing factors. | INC records |
| **RS.AN-06** Actions performed during an investigation are recorded, and the records' integrity and provenance are preserved | Medium | Achieved | Records are kept in git: every edit is a commit; corrections are struck through, not overwritten. | INC records |
| **RS.AN-07** Incident data and metadata are collected, and their integrity and provenance are preserved | Low | Partially achieved | Evidence kept ad hoc (evidence directories, logs); no integrity/chain-of-custody practice. |  |
| **RS.AN-08** An incident's magnitude is estimated and validated | Low | Partially achieved | Impact recorded per incident. | INC records |
| **RS.CO** Response activities are coordinated with internal and external stakeholders as required by laws, regulations, or policies | | | | |
| **RS.CO-02** Internal and external stakeholders are notified of incidents | Low | Partially achieved | Tenants informed directly; no notification procedure. |  |
| **RS.CO-03** Information is shared with designated internal and external stakeholders | Low | Partially achieved | Incident records published on the docs site. |  |
| **RS.MI** Activities are performed to prevent expansion of an event and mitigate its effects | | | | |
| **RS.MI-01** Incidents are contained | Medium | Largely achieved | Containment by segmentation and per-tenant isolation. *Gap: No written procedure for isolating a compromised host.* |  |
| **RS.MI-02** Incidents are eradicated | Medium | Largely achieved | Rotations recorded as changes. *Gap: A compromised host is eradicated by rebuilding from code in practice, but this is not written as a procedure.* | [CHG-0035](/docs/changes/2026/0035-exposed-credentials/), [CHG-0064](/docs/changes/2026/0064-vault-rekey/) |

### Recover (RC)

| Outcome | Priority | Status | Today | Evidence |
|---|---|---|---|---|
| **RC.RP** Restoration activities are performed to ensure operational availability of systems and services affected by cybersecurity incidents | | | | |
| **RC.RP-01** The recovery portion of the incident response plan is executed once initiated from the incident response process | Medium | Largely achieved | Recovery runbooks followed in [INC-0004](/docs/incidents/2026/0004-core-router-lost/) (core router) and [INC-0008](/docs/incidents/2026/0008-home-access-switch-failure/) (home switch). *Gap: No recovery plan for losing the whole kit or the Builder (R-06).* | [INC-0004](/docs/incidents/2026/0004-core-router-lost/), [INC-0008](/docs/incidents/2026/0008-home-access-switch-failure/) |
| **RC.RP-02** Recovery actions are selected, scoped, prioritized, and performed | Medium | Largely achieved | Rebuild from Builder artifacts; cold spares. *Gap: A full-site rebuild has not been exercised.* | [CHG-0110](/docs/changes/2026/0110-hypervisors-hands-free/), [CHG-0092](/docs/changes/2026/0092-builder-repave-f44/) |
| **RC.RP-03** The integrity of backups and other restoration assets is verified before using them for restoration | Medium | Achieved | make backup-verify; restore rehearsals. | [CHG-0061](/docs/changes/2026/0061-core-router-restore-rehearsal/), [CHG-0108](/docs/changes/2026/0108-restore-one-part/) |
| **RC.RP-04** Critical mission functions and cybersecurity risk management are considered to establish post-incident operational norms | Low | Partially achieved | Recovery runbooks restore the core router and management services first; the build sequence orders a full rebuild. *Gap: No statement of which tenant-facing services matter most while recovering.* |  |
| **RC.RP-05** The integrity of restored assets is verified, systems and services are restored, and normal operating status is confirmed | Medium | Achieved | Post-rebuild verification and baseline comparison. | [CHG-0061](/docs/changes/2026/0061-core-router-restore-rehearsal/) |
| **RC.RP-06** The end of incident recovery is declared based on criteria, and incident-related documentation is completed | Low | Achieved | An incident closes when every corrective and preventive action is Done or Declined, and every follow-up is Done, Declined or Scheduled with a link. |  |
| **RC.CO** Restoration activities are coordinated with internal and external parties | | | | |
| **RC.CO-03** Recovery activities and progress in restoring operational capabilities are communicated to designated internal and external stakeholders | Low | Partially achieved | Progress kept in INC records. |  |
| **RC.CO-04** Public updates on incident recovery are shared using approved methods and messaging | Low | Partially achieved | Incident records published publicly. |  |
