---
title: "Fitboard: Project Plan"
linkTitle: "Project Plan"
weight: 1
tasks_completed: 3
tasks_in_progress: 1
tasks_planned: 20
---

# Fitboard: Project Plan

A Wi-Fi display of the owner's exercise, fed by a backend that reads Garmin. It was shaped in the
[Fitboard proposal](https://github.com/cdeever/fitboard/blob/main/docs/content/docs/architecture/proposals/fitboard.md),
which this plan builds.

**Roadmap item:** [Fitboard](/docs/roadmap/fitboard/)

{{< overall-progress >}}

**Legend:** ✅ Complete | 🔄 In Progress | ⏳ Planned

---

## Scope

**The owner sees at a glance how much they have exercised and how long it has been, without opening
an app.**

```
Garmin ──HTTPS──▶ backend (workload) ──▶ MQTT broker ──▶ display (IoT Wi-Fi)
                  keeps activities,       one retained      draws what
                  does the sums           message           it is sent
```

**The rules the numbers follow**

- Every run counts, treadmill and trail included, for the miles and for "days since last run".
- Day, week, month and year are calendar periods in the owner's local time; the week starts on
  Sunday.
- The streak is days in a row with any activity, of any sport. Today does not break it until it is
  over.

**What the platform and Garmin impose**

- **A workload has no backup, and a replaced one starts empty.** The store is a copy of what Garmin
  holds, so the backend must be able to fill it again by itself.
- **Garmin's Personal API is pull only.** Its key lasts at most a year and its access tokens 24
  hours, and its request limit is not published.
- **The Garmin key and the owner's activities never enter the repository**, which is public.

---

## Versions

### v1, the MVP (current)

The owner goes for a run, the watch syncs, and the running screen changes with nobody touching it.

**Done when:**

- [ ] The backend on the `fitboard` workload reads activities of every sport from Garmin's Personal API on a schedule, and fills an empty store by itself. Checked by wiping the store and watching it refill. {{< added "2026-12-31" >}}
- [ ] The six numbers (miles for the day, week, month and year, days since the last run, the active-day streak) match Garmin Connect for the same dates. Checked by hand against the owner's account, with tests for Sunday weeks, treadmill runs, the streak and midnight. {{< added "2026-12-31" >}}
- [ ] The display shows the running screen over the IoT Wi-Fi, and comes back by itself after a power cut. {{< added "2026-12-31" >}}
- [ ] A real run changes the miles and sets "days since last run" to 0 within 30 minutes of the watch syncing, with nobody touching anything. {{< added "2026-12-31" >}}
- [ ] With Garmin cut off, the display keeps the last numbers and says when they are from. {{< added "2026-12-31" >}}

Frozen 2026-12-31. A new idea goes to v2 or Later; changing a point is the owner's call, noted here
with its date. A soak was considered and left out by the owner the same day.

**Not in v1:** the biking and swimming screens and the carousel (v2); the gym screen, a new display
board, goals, and comparison with last year (Later).

### v2 (next)

Biking and swimming join running, and the display moves through the screens by itself. The biking
screen has three sections, road, mountain and stationary; the swimming screen has two, pool and open
water. Garmin tells the swims and the stationary rides apart. Road and mountain rides are told apart
only if the owner records them as such, on the watch or by changing the type in Garmin Connect. If
the owner has picked a new display board by then, it may join v2, so that the screens are laid out
once. Its definition of done is written when it becomes current.

### Later

- The gym screen, once it is known what it should show
- A new display board, if it does not join v2
- Goals for each sport, and pace against them
- This year compared with the same date last year
- Streaks of weeks
- A warning on the display before the Garmin key expires

---

## v1: What Garmin Gives 🔄

First, because the answers can change the design.

- ✅ The owner makes a Personal API key in Garmin Connect, kept out of the repository {{< added "2026-12-31" >}}
- ✅ Find how far back activities are answered, and whether an export must be imported for the streak and "days since" to start right: the whole history, back to 2006, so no import {{< added "2026-12-31" >}}
- ✅ Record how a run, a treadmill run and each other sport is labeled, with v2's rides and swims noted while there (below) {{< added "2026-12-31" >}}
- 🔄 Find the request limit, and confirm that asking about every 15 minutes stays under it: no limit is published or named in the answers, and 31 requests in 21 seconds were not refused; still to confirm over days of polling {{< added "2026-12-31" >}}

**Garmin's Personal API gives v1 what it needs, read from the owner's account on 2026-12-31.**

- **History:** the activity list goes back to 2006, a hundred activities to a request. The whole of
  it took 21 seconds, so filling an empty store is quick.
- **Runs:** `running`, `treadmill_running`, `trail_running` and `street_running` each have a type of
  their own, and every activity has a start time in local time and in UTC. A few runs have no
  distance.
- **Swims:** pool (`lap_swimming`) and open water (`open_water_swimming`) are told apart.
- **Rides:** Garmin has types for road and mountain biking, but the owner's outdoor rides are all
  recorded as plain `cycling`. Only stationary rides (`indoor_cycling`) stand apart.
- **Multisport:** a few activities are `multi_sport`. Whether their legs are also listed as
  activities of their own is not yet known.

---

## v1: Decisions ⏳

Written as ADRs in the `fitboard` repository, when the work reaches them.

- ⏳ ADR: where activities are kept (SQLite beside the service is recommended; MySQL was the first idea) {{< added "2026-12-31" >}}
- ⏳ ADR: what the backend is written in {{< added "2026-12-31" >}}
- ⏳ ADR: whether the firmware starts from EdS's cover screen {{< added "2026-12-31" >}}
- ⏳ ADR: the message the display is sent, so that a new board needs only new drawing code {{< added "2026-12-31" >}}

---

## v1: Repository and Tenant ⏳

- ⏳ The repository's `CLAUDE.md`, its documentation site with places for records, and CI {{< added "2026-12-31" >}}
- ⏳ `fitboard` admitted as a tenant {{< added "2026-12-31" >}}
- ⏳ Its Terraform: the workload, the broker accounts and the display's Wi-Fi key (a change record in `fitboard`) {{< added "2026-12-31" >}}

---

## v1: Backend ⏳

- ⏳ Garmin client: tokens renewed daily from the key, requests on a schedule, rate-limit answers respected {{< added "2026-12-31" >}}
- ⏳ Store of activities, filled again by itself when empty {{< added "2026-12-31" >}}
- ⏳ The six numbers, with tests for Sunday weeks, treadmill runs, the streak and midnight {{< added "2026-12-31" >}}
- ⏳ A multisport activity's running leg counted once, neither missed nor doubled {{< added "2026-12-31" >}}
- ⏳ Publishing: one retained message, sent after each change and at midnight, saying when Garmin last answered {{< added "2026-12-31" >}}
- ⏳ Deployed to the workload, the Garmin key supplied as a secret (a change record in `fitboard`) {{< added "2026-12-31" >}}

---

## v1: Display ⏳

- ⏳ Running screen laid out for the ESP32-2432S028R's 320 x 240 pixels and agreed with the owner {{< added "2026-12-31" >}}
- ⏳ Firmware: Wi-Fi, the broker over TLS, and the running screen drawn from the message {{< added "2026-12-31" >}}
- ⏳ Reconnecting by itself, and marking numbers that are old {{< added "2026-12-31" >}}
- ⏳ Flashed and on the desk (a change record in `fitboard`) {{< added "2026-12-31" >}}

---

## v1: Proof ⏳

- ⏳ The store wiped and refilled; the numbers compared with Garmin Connect {{< added "2026-12-31" >}}
- ⏳ The display's power pulled; Garmin cut off {{< added "2026-12-31" >}}
- ⏳ A real run timed from the watch syncing to the display {{< added "2026-12-31" >}}
