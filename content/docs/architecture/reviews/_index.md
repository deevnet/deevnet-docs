---
title: "Reviews"
weight: 9
bookCollapseSection: true
---

# Architecture Reviews

**A review assesses the site as it stands against a stated set of criteria, on a date.** It reads the
code, the inventory and the records, and reports what it finds, with evidence. Like a
[decision record](/docs/architecture/decisions/), it is point-in-time: it is not rewritten as the
site changes.

**A review decides nothing.** Its findings and recommendations are inputs. Each one that is acted on
closes through the usual records: an ADR for a decision, a change record for work on the site.

| Review | Date | Criteria |
|---|---|---|
| [NIST CSF 2.0 Baseline](2026-12-csf-baseline/) | 2026-12-17 | The 106 outcomes of the NIST Cybersecurity Framework 2.0, scored for current state as the end-of-2026 baseline, with findings and quarterly re-scores through 2027 |
| [Tenant PKI](2026-10-tenant-pki/) | 2026-10-21 | The tenant PKI direction (ADR-0039 to ADR-0042) against the Mobile Factory as the one place tenants are created: stable CA custody, deliberate PKI availability, enforceable boundaries, rebuild from code. Round 3 (2026-10-25) records the owner's decisions |
| [Rebuild and Access](2026-10-rebuild-and-access/) | 2026-10-06 | Clean rebuilds, no circular rebuild dependencies, everything as code, practical accounts and access |
