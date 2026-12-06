---
title: "Hardware Register"
weight: 3
---

# Hardware Register

Every physical unit Deevnet runs on, one row each: when it was made, when it went into service, and
when it is due for replacement under [Hardware Service Life](/docs/policies/lifecycle-management/hardware-service-life/).
A unit is due at the earlier of its manufacture date plus its class's design life, and its
in-service date plus its service life. Both dates matter because most units are bought refurbished
or used. Parts with their own lifecycle, such as UPS batteries and drives, open beneath the unit
they are installed in from its ▸. A unit's row says when a part inside it is overdue or due within
a year, so nothing needs opening to see it. The register is drawn from `data/hardware_register.yaml`, and ages are as of the site's
last build.

Serial numbers are deliberately not published. A manufacture date decoded from a serial number is
recorded, but the serial number is not.

---

## Mobile

**Mobile's units are recorded, but most of their dates are not yet known.** Until they are, each
shows as Unknown.

{{< hardware-register site="mobile" >}}

## Home

**Home's units are legacy: in use, but from before the home site is built.** They are recorded so
the [home site](/docs/roadmap/site-work/home-site/)'s hardware refresh starts from what is actually
there. Each row is retired when the refresh replaces it.

{{< hardware-register site="home" >}}

## Retired

**A retired unit keeps its row and its dates, as history.**

{{< hardware-register status="retired" >}}

