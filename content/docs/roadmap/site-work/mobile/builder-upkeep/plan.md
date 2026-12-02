---
title: "Builder Upkeep: Project Plan"
linkTitle: "Project Plan"
aliases:
  - /docs/projects/builder-upkeep/
  - /projects/builder-upkeep/
weight: 20
tasks_completed: 2
tasks_in_progress: 0
tasks_planned: 2
---

# Builder Upkeep: Project Plan

The Builder's own disks and links, as it is used: space where the work happens, and a way onto the
home network when the factory is parked there.

**Roadmap item:** [Builder Upkeep](/docs/roadmap/site-work/mobile/builder-upkeep/)

{{< overall-progress >}}

**Legend:** ✅ Complete | 🔄 In Progress | ⏳ Planned

---

## Space ✅

`/home` is a 20 GB volume and was 96% full on 2026-11-01, mostly Podman's image store, the Go
module cache and build caches, while `/srv` had 774 GB free.

- ✅ Rebuild or reconfigure the Builder with more space for `/home`: the builder kickstart gives it
  60 GB ([CHG-0091](/docs/changes/2026/0091-temporary-builder-f44/)), which the Builder took when
  it was repaved ([CHG-0092](/docs/changes/2026/0092-builder-repave-f44/), 2026-11-26) {{< added "2026-11-01" >}}
- ✅ Keep Podman's storage and `GOPATH` under `/srv`, so build caches stop filling `/home` {{< added "2026-11-01" >}}.
  The workstation role puts each dev user's Podman image store, `GOPATH` and `GOCACHE` in
  `/srv/cache/<user>` (`workstation_cache_root`), through `~/.config/containers/storage.conf` and
  `~/.config/go/env` (`deevnet.builder` #67). Done on both builders on 2026-12-02; on
  `dv00bld001p01`, `/home` went from 6.3 GB used to 3.5 GB

  **Moving a user's existing caches** is a one-off by hand after the role's first run, before any
  `podman` command (which would start the new store empty). Copy only the image data, because
  Podman's database records the store's path:
  `podman unshare cp -a ~/.local/share/containers/storage/overlay{,-images,-layers,-containers} /srv/cache/$USER/containers/storage/`,
  then `sudo restorecon -R /srv/cache/$USER/containers`, check `podman images` lists what it did,
  and remove the old store with `podman unshare rm -rf ~/.local/share/containers/storage`. Named
  volumes and containers do not come across. Go's caches copy plainly (`cp -a ~/go/.` and
  `~/.cache/go-build/.`); the old module cache is read-only, so `chmod -R u+w ~/go` before removing
  it. `dv02bld001v01` had no caches to move: the role was applied there the same day, and a pulled
  image ran and a Go program built from `/srv/cache`

---

## Wi-Fi onto the home network ⏳

The Builder has a Wi-Fi radio it does not use (`wlp3s0`, a Realtek RTL8821CE). Its upstream leg is
meant to join whatever network is there.

- ⏳ Join the home network over Wi-Fi when the factory is parked there, during a maintenance window:
  a Mac at home reaches the Builder, and the Builder reaches the home Pis (EdS ADR-0053) {{< added "2026-11-01" >}}
- ⏳ A record deciding how the upstream leg joins the house, and what it is called there {{< added "2026-11-01" >}}
