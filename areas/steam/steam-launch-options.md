---
uid: 5829f287-6cbf-49bd-abaa-2303d3075376
title: steam-launch-options
kind: ""
source: ""
date: ""
tags: []
people: []
related: []
---
# Steam Launch Options

Crawled from Steam `localconfig.vdf` (11 games with configured launch options).

## Per-Game Launch Options

| Game | Steam App ID | Launch Options |
| :--- | :--- | :--- |
| **Barotrauma** | `602960` | `$HOME/bin/cpit launch -- %command%` |
| **Deep Rock Galactic** | `548430` | `$HOME/bin/cpit launch -- %command%` |
| **Deep Rock Galactic: Rogue Core** | `2605790` | `$HOME/bin/cpit launch -- %command%` |
| **Forza Horizon 6** | `2483190` | `$HOME/bin/forza-radio-launcher.sh %command%` |
| **Gray Zone Warfare** | `2479810` | `MANGOHUD=1 $HOME/bin/cpit launch -- %command%` |
| **HELLDIVERS 2** | `553850` | `MANGOHUD=1 $HOME/bin/cpit launch -- %command%` |
| **MechWarrior 5: Mercenaries** | `784080` | `$HOME/bin/cpit launch -- %command%` |
| **No Man's Sky** | `275850` | `__GL_SHADER_DISK_CACHE_SKIP_CLEANUP=1 __GL_SHADER_DISK_CACHE_SIZE=10737418240 $HOME/bin/cpit launch -- %command% --novid` |
| **Nuclear Option** | `2168680` | `PULSE_SINK=stereo_upmix WINEDLLOVERRIDES="winhttp=n,b" $HOME/bin/cpit launch -- %command%` |
| **Redout 2** | `1799930` | `$HOME/bin/cpit launch -- %command%` |
| **Space Engineers** | `244850` | `$HOME/bin/cpit launch -- %command%` |

## Common Flag Building Blocks

| Flag / Prefix | Purpose |
| :--- | :--- |
| `PULSE_SINK=stereo_upmix` | Route game audio to the `stereo_upmix` PipeWire/PulseAudio sink |
| `WINEDLLOVERRIDES="winhttp=n,b"` | Required on Proton/Linux so BepInEx's `winhttp.dll` loads |
| `MANGOHUD=1` | Enable MangoHud performance overlay |
| `__GL_SHADER_DISK_CACHE_SKIP_CLEANUP=1 __GL_SHADER_DISK_CACHE_SIZE=10737418240` | Persist up to 10 GiB NVIDIA shader cache without auto-pruning |
| `$HOME/bin/cpit launch -- %command%` | Auto-start CPit daemon, activate matching profile + companions, and revert to `idle` on exit |
| `$HOME/bin/cpit launch --no-revert -- %command%` | Same as above, but keep the active CPit profile after game exit |
