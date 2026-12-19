---
title: "Power Inventory"
weight: 6
---

# Power Inventory

Every load the mobile kit powers, one row each: what it takes in, the supply it runs from today,
what it is rated for, what it was measured at, and the DC rail a single shared supply would feed it
from. It is the basis for sizing one mains-fed supply for the whole kit in place of a brick per box.
It records what is there and what limits sharing; it does not choose the supply. The inventory is
drawn from `data/power_inventory.yaml`, whose rows name their unit in the
[Hardware Register](/docs/platforms/hardware/register/) where there is one.

---

## Mobile

**Each load's rated draw comes from its maker's datasheet, linked from the figure.** Measured
figures are taken at the wall, with the load's own brick in line, by the method below. Until a load
is measured its cells show —.

{{< power-inventory site="mobile" >}}

## Totals by rail

**A shared supply is sized from the sum of each rail's peaks, not their ratings.** A load's sizing
figure is its measured peak. Until it is measured, its rated draw stands in, or where the maker
publishes none, its adapter's rating, which overstates it; each row says how many of its loads are
not yet measured. A part powered through another load, such as a HAT or a bus-powered drive, is in
that load's figure and left out of the totals. Laptops and the monitor count as nothing until their
models are recorded. "Always on" is the kit at work; "everything on" adds the loads
that are only sometimes on, such as the test-bench hypervisors and laptops charging.

{{< power-inventory site="mobile" show="totals" >}}

## Measuring

**Each load is measured at the wall, through its own brick, three ways.** A plug-in meter (a
Kill-A-Watt or a metering smart plug) goes between the outlet and the load's supply, and records:

- **Idle**: the site up and quiet, the load's own services running, nothing else asked of it. Read
  after the figure has settled for a minute.
- **Load**: the load working as hard as it does in practice. On a hypervisor, the Builder or a Pi,
  `stress-ng --cpu 0 --timeout 120s` with its disks busy; on the AP, clients moving data; on the
  backup drive, a backup run. Read the highest steady figure.
- **Peak**: the highest figure from a cold start, with the meter's maximum hold if it has one.
  Power-on draws more than either of the others on some loads, and the shared supply has to start
  them all at once.

**The brick's own loss is counted, on purpose.** A shared supply replaces the bricks, so the figure
it has to carry is the load's DC draw, a little under the wall figure. Measuring at the wall errs on
the side of a supply big enough. Each measured row records the method and the day.

## Constraints on a shared supply

**Dell's hypervisors expect a Dell adapter, identified over a pin in the barrel.** The OptiPlex
Micro takes 19.5 V on a 4.5 mm barrel whose centre pin reads the adapter's rating. Dell says an
adapter it finds too small gives no power, no display or a warning, and owners report the processor
held near its lowest speed on adapters it cannot identify. A shared 19.5 V rail has to reach each
Dell through something that identifies as a Dell adapter of the right size: 65 W for the 7050's
35 W processor and 90 W for a 7060's, or 130 W if a 7060 carries a 65 W processor.

**The access switch has its own mains supply inside it, and no DC input.** The SG2218 stays on mains
whatever the rest of the kit runs from.

**The access point needs PoE at 42.5 to 57 V.** It runs from the injector supplied with it,
since the switch has no PoE. A shared supply either keeps that injector on mains or feeds a DC PoE
injector.

**The edge router needs 5 V at up to 4 A, with no USB-C PD negotiation.** A USB-C port that offers
only PD's 3 A at 5 V is not enough for it at full load.

**A Raspberry Pi 4 needs 5.1 V at its connector, and long or thin leads drop it.** Below about
4.63 V the board flags undervoltage and slows down. On a shared 5 V rail, each Pi needs a short,
heavy lead or its own regulator near the board.
