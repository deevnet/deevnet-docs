---
title: "INC-0008: The Home Access Switch Died, Taking the Home Network With It"
weight: -8
---

# INC-0008: The Home Access Switch Died, Taking the Home Network With It

| | |
|---|---|
| **Date** | 2026-12-06 |
| **Site** | home |
| **Systems** | The home network's access switch, a Ubiquiti UniFi USW-24-G2 (failed; its old hardware page survives only in the [`archive/home-site-2026-09`](https://github.com/deevnet/deevnet-docs/blob/archive/home-site-2026-09/content/docs/platforms/network/access-switch/_index.md) tag); its core router; the cold-spare Netgear JGS524 now in its place; the `eds` tenant's backend Raspberry Pi and devices. Home is not yet built as a Deevnet site, so none of these has an inventory name |
| **Severity** | Total loss of the home network and its internet, from an unknown time overnight until about 07:25. `eds` lost its backend and its console; the mobile kit, parked at home, lost its internet upstream. Recovery took about ten minutes from first sighting, two trips to the basement, and needed a cold-spare switch and no service restarts. No data lost |
| **Status** | **Open · Mitigated.** Service runs on the cold-spare Netgear JGS524, an unmanaged switch. Why the UniFi switch failed is not established, the shared UPS is unexamined, and the spare is not the switch home should run on. Its replacement, a TP-Link TL-SG3428, is on order (action 1) |
| **Times** | EST (UTC−5), approximate: from the operator's recollection, not from logs |

---

## Summary

**The home site's access switch, a UniFi USW-24-G2, stopped passing traffic sometime before 07:15,
and a power cycle did not bring it back.** Every wired device behind it, the core router's uplinks
included, lost the network. The first sign was the `eds` light bar blinking red; the cause was
found by walking from the tenant back to the rack, where the core router had lost half its
activity lights and the switch showed none at all. A cold-spare Netgear JGS524 took its cables,
and the network, the internet and `eds` came back without anything else being restarted, about
ten minutes after the first sighting.

How the switch failed is not known. It shares two second-hand APC UPS units, made in 2000 and 2001, with two
earlier power-supply failures at this site, years ago. Nothing links the UPS units to any
of the three, but nothing rules them out either, and their age alone is reason to examine them.

## Impact

- **Home network and internet:** down for every wired device behind the switch, from an unknown
  time overnight until about 07:25. The start is unknown, so the total duration is too.
- **`eds`:** the stand's light bar lost its backend Raspberry Pi, and the console at
  `console.eds.deevnet.net` did not answer.
- **Mobile:** its Wi-Fi stayed up, but it had no internet: parked at home, its upstream is the home
  network ([ADR-0047](/docs/architecture/decisions/substrate/0047-mobile-to-home-site-link/)).
- **Data:** none lost that is known of. Full substrate and tenant health has not yet been checked
  (action 2).

## Detection

**Found by a tenant, not by the substrate.** At about 07:15 the `eds` light bar was blinking
red, its sign for losing the backend Pi. Nothing watches the home network or its switch, so the
first anyone knew of a site-wide failure was a tenant symptom, read at first as that tenant's own
fault. When the switch failed is not known: the light bar is the only record, and nobody was
looking at it overnight.

## Timeline

Approximate, from the operator's recollection: the first sighting at about 07:15, and service back
about ten minutes later. The steps between were not timed.

| When | What happened |
|---|---|
| Overnight, unknown | The UniFi switch stops passing traffic |
| ~07:15 | The `eds` light bar is seen blinking red |
| ~07:15 | First trip to the basement: the backend Pi is rebooted, on the assumption the fault is `eds`'s own. The switch's dark ports go unnoticed |
| | Back upstairs, `console.eds.deevnet.net` still does not answer. Mobile has Wi-Fi but no internet. The operator asks why an internet outage would stop an idle `eds`, and turns to the home network |
| | Second trip: the core router is on, but half its network activity lights are out. The router is rebooted, which turns out to be unnecessary |
| | The UniFi switch has no activity lights on any port. A power cycle does not bring it back |
| | The cold-spare Netgear JGS524 is fetched and every cable moved to it |
| ~07:25 | The home network and internet come back. `console.eds.deevnet.net` answers; `eds`'s services reconnect by themselves |

## Symptoms

- The `eds` light bar blinking red: no backend.
- `console.eds.deevnet.net` unreachable, before and after the Pi's reboot.
- From mobile: Wi-Fi associated, no internet.
- The home core router powered and running, with half its network activity lights out.
- The UniFi switch: power, but no port activity lights. Unchanged after a power cycle.

## Investigation

1. **First read: `eds`'s own fault.** The light bar names the backend Pi, so the Pi was rebooted.
   The switch beside it was already dark, but nobody was looking at it. The console still did not
   answer, so the Pi was not the whole story.
2. **Mobile had no internet either.** That moved the question off `eds`. An idle `eds` talks to
   its own backend on the local network; it has no reason to stop working because the internet
   is down. Both failing at once pointed at something they share: the home network.
3. **The core router was up with half its lights out.** It was rebooted first, which changed
   nothing. Then **the switch was dark**: no port lights on a switch with every wired device behind
   it says the switch, not the router.
4. **A power cycle did not revive it; a different switch fixed everything.** Moving the same
   cables to the spare restored the network at once, which leaves the switch, and not a cable, a
   port on the router or the router itself, as the failed part.

The switch has not been opened or tested since (action 3).

## Root cause

**The UniFi access switch failed, by a mechanism not yet established.** The evidence is that it
showed no port activity, did not recover from a power cycle, and that replacing it alone restored
the network. Whether it was the switch's own power supply, its board, or something upstream of it
in the power feed is open.

## Recovery

The cold-spare Netgear JGS524, a 24-port unmanaged Gigabit switch already on hand, took every
cable from the UniFi switch. Because home has no VLANs yet, the spare needed no configuration: no VLANs, trunks or port profiles to
restore. The network and internet came back on connection.

`eds` recovered by itself; no service was restarted by hand. Confirmed afterwards:

- the home network, and internet from it
- the `eds` console at `console.eds.deevnet.net`
- `eds`'s `nowplayd` and `lightd` services running
- the song detector and `lp-stand-01` connected

The console showed iTunes, Spotify and `cover-screen-01` as disconnected or inactive. Spotify is
disabled on purpose. Whether iTunes and `cover-screen-01` should have been connected has not been
checked (action 2).

The site is left on the JGS524. Being unmanaged, it can carry no VLANs, so it is not what home
should run on (action 1).

## Contributing factors

- **Nothing watches the home network.** Home is not yet a built Deevnet site, so the switch, the
  router and the uplink have no monitoring and no alerts. The failure was found through a tenant,
  at an unknown time after it began.
- **The symptom pointed at the tenant.** `eds`'s light bar said "no backend", which is true and
  local, so the first move was a reboot of the wrong device, and the second, the router, was
  also unnecessary. Nothing distinguishes "my backend is
  down" from "the network under me is down".
- **Two UPS units a quarter-century old.** The rack is supplied by a dedicated 120 V, 20 A
  circuit, through two APC UPS units, bought used on
  eBay, possibly after 2007, on dates not known. Inspected on 2026-12-06, with their manufacture
  dates decoded from their serial numbers:

  | Model | Manufactured | Age |
  |---|---|---|
  | APC SU700RM2U | April 2000 | 26 years |
  | APC SU1400RM2U | September 2001 | 25 years |

  Both are well past the service life expected of a UPS. Two earlier failures at this site share
  them as a possible common dependency: an ESXi host's power supply failed, and the
  core router's 12 V power supply failed, both years ago, on dates not recorded. Whether the three
  failed devices sat on the same UPS is not known, and nothing shows the UPS units caused any of
  them.

### What made recovery easy

Worth recording, because some of it will not stay true:

- `eds`'s light bar gave an immediate, visible sign that something was wrong.
- A compatible cold spare was on hand; nothing had to be bought or shipped.
- **Home has no VLANs.** Any switch would do. Once home is built with segmentation, a replacement
  switch needs its VLANs, trunks and port profiles before anything works (action 8).
- `eds`'s services reconnected on their own once the network was back, with no restart order to
  follow. That is the tenant design working as intended.

## Corrective actions

| # | Action | Where | Status |
|---|--------|-------|--------|
| 1 | Replace the temporary Netgear JGS524 with a permanent managed switch (see follow-up 12 for which) | home, the rack | {{< action-status "In Progress" >}} ordered 2026-12-07: a TP-Link TL-SG3428, a JetStream 24-port Gigabit L2+ managed switch from the Omada family. It goes in when it arrives; on arrival, check its hardware version supports Omada management |
| 2 | Check substrate and tenant health after the outage, including whether iTunes and `cover-screen-01` in `eds` should be connected | home; `eds` | {{< action-status "Open" >}} |
| 3 | Examine the failed UniFi switch, where safe and practical: its power supply first, then whether it powers on alone, off the UPS | the failed switch | {{< action-status "Open" >}} |
| 4 | Record the make, model and manufacture date of every UPS unit in the rack, and which devices each one feeds, including what fed the ESXi host and the core router when they failed | home, the rack | {{< action-status "In Progress" >}} models and manufacture dates recorded 2026-12-06 ([Contributing factors](#contributing-factors)); which devices each feeds is still to record |

## Preventive actions

| # | Action | Where | Status |
|---|--------|-------|--------|
| 5 | Measure the rack's actual power draw, network and compute separately, to size any replacement UPS | home, the rack | {{< action-status "Open" >}} |
| 6 | Replace both APC UPS units, as a priority: at 25 and 26 years old they are a risk whether or not they caused any failure. The choice waits on action 5 (follow-up 13 holds the candidate) | home, the rack | {{< action-status "Open" >}} |
| 7 | Monitor the access switch itself, and alert on it, as part of building home, with alerts that say "the network is down" separately from a tenant's "my backend is down" | observability, home | {{< action-status "Open" >}} |
| 8 | Before home gets VLANs: record its switch port assignments, back up the switch configuration, keep a managed cold spare that can take that configuration, and rehearse the swap | home; the runbook | {{< action-status "Open" >}} |
| 9 | Keep the recovery documentation readable with the network down: an offline copy at home | the docs | {{< action-status "Open" >}} |
| 10 | UPS telemetry and power-event alerts, over USB with Network UPS Tools (NUT), and a graceful shutdown of the Proxmox hosts on low battery. Home has no metrics, logs or alerting yet: VictoriaMetrics, VictoriaLogs and the alerting run only on the mobile kit, so this waits on home getting its own, as part of [building home](/docs/roadmap/site-work/home-site/) | observability, home | {{< action-status "Open" >}} |
| 11 | Bring physical infrastructure into lifecycle management: UPS units, switches and power supplies recorded with their age, and replaced on a plan rather than on failure | lifecycle | {{< action-status "Done" >}} 2026-12-06: the [Hardware Register](/docs/platforms/hardware/register/) and the [Hardware Service Life](/docs/policies/lifecycle-management/hardware-service-life/) policy ([#579](https://github.com/deevnet/deevnet-docs/pull/579)); what follows is planned in [Hardware Lifecycle](/docs/roadmap/infrastructure/substrate/hardware-lifecycle/) |

## Follow-ups

| # | Follow-up | Where | Status |
|---|-----------|-------|--------|
| 12 | Decide whether home's access switching follows mobile's, TP-Link Omada ([ADR-0050](/docs/architecture/decisions/substrate/0050-omada-network-devices/)): one configuration model and automation, one firmware lifecycle, and spares that fit either site. The switch ordered for action 1 is from the Omada family, so home can follow mobile; the decision is still to be written | an ADR, or an amendment to ADR-0050 | {{< action-status "Open" >}} |
| 13 | Choose the replacement UPS. A candidate is the CyberPower CP1500PFCRM2U: 1500 VA / 1000 W, rack-mount, pure sine wave, automatic voltage regulation, USB for NUT, advertised at $359.99 each. Two units, one for network and one for compute, each sized to carry the whole rack alone: a smaller failure domain, room to grow, and if one fails everything moves to the other. Not chosen until action 5's measurement | home, the rack | {{< action-status "Open" >}} |

## Lessons learned

- **Read a tenant symptom against the layer under it before acting on the tenant.** Two unrelated
  things failing at once, here an idle `eds` and mobile's internet, point at what they share.
- **Write the times down during the incident.** This record cannot say how long home was down, or
  how long recovery took, because nobody noted when anything happened.
- **A cold spare is only a spare for the configuration it can carry.** An unconfigured switch
  restored home because home has no VLANs. That stops being true the day home is segmented.
- **Physical infrastructure ages out like software does, but nothing tracks it.** Three power-side
  failures at one site, on equipment of unknown age, is a pattern worth examining before the
  fourth.

## Related changes

- None. No change was under way at home, and the swap to the spare was an emergency repair, not a
  change.

## Related decisions

- [ADR-0047](/docs/architecture/decisions/substrate/0047-mobile-to-home-site-link/), which makes the home network mobile's upstream while the kit is at home
- [ADR-0050](/docs/architecture/decisions/substrate/0050-omada-network-devices/), the switching platform mobile runs, and the candidate for home (follow-up 12)

## Related runbooks

- None used: home has no runbook yet. Action 8 writes the switch-replacement procedure
