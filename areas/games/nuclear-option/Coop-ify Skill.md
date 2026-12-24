---
uid: 03c2b92c-5754-4b54-88fc-b2d17c42305c
title: Coop-ify Skill
kind: runbook
source: self
date: 2026-12-23
tags: []
people: []
name: coopify
description: Convert a Nuclear Option mission .json into a 1-2 player co-op copy with $200M join funds, unlimited vehicle cargo and nukes for the players, 6 AI aircraft per side, and an enemy limited to 2 starting warheads. Use when the user asks to coop-ify, co-op convert or rebalance a Nuclear Option mission.
related: []
---

# Coop-ify a Nuclear Option mission

`~/.claude/skills/coopify/coopify.py` makes the edits. Do not edit mission JSON by
hand. It writes a new mission folder beside the original and never changes the
original.

## AI aircraft: always 6 per side

Each faction has **6 AI aircraft, regardless of player count**. Players are on
top of that, and joining does not remove an AI aircraft:

| Players | Your side | Enemy |
|---|---|---|
| 1 | 6 AI + 1 player = 7 | 6 |
| 2 | 6 AI + 2 players = 8 | 6 |

The script does this with `AIAircraftLimit` 6, `addAIPerEnemyPlayer` 0 and
`reduceAIPerFriendlyPlayer` 0 on every faction.

## 1. Gather inputs

- **Mission file.** On Linux it should be
  `~/.config/unity3d/Shockfront/NuclearOption/Missions/<name>/<name>.json`; on
  Windows, `AppData\LocalLow\Shockfront\NuclearOption\Missions\...`. Built-in
  missions are not files: the user must open one in the mission editor and use
  Save As first.
- **Player faction.** `Boscali` (BDF, default) or `Primeva` (PALA).
- **Players.** 1 or 2 (default 2). This sizes the faction funds top-up.
- **Starting rank.** 1 unless the user says otherwise.
- **Carriers.** If the map has water (any entry in `ships`, or the user says so)
  and the user has not said what they want, ask:

  > Add carriers for your side? The Hyperion launches Cricket, Chicane,
  > Compass, Ibis, Ifrit and Medusa. The Annex launches Cricket, Chicane,
  > Vortex, Tarantula and Medusa (the wiki also lists the Vagrant).
  > Choose none, Hyperion, or both.

  Never add ships to a landlocked map. Add carriers for the enemy too only if
  asked.

## 2. Preview, then write

```sh
python3 ~/.claude/skills/coopify/coopify.py MISSION.json --dry-run \
  [--faction Primeva] [--players N] [--rank N] [--carrier none|hyperion|pair] [--enemy-carriers]
```

Show the change table, then run again without `--dry-run` (`--name` picks the
folder; the default is `<original>_Coop`).

New carriers go 1 km east of an existing ship of that faction. If it has none,
pass `--carrier-pos FACTION X Z` with deep-water coordinates from the user.

## 3. Report

Give the change table and every warning, and say these once:

- At rank 1, aircraft above rank 1 (Tarantula, Vortex, Ifrit, Medusa,
  Darkreach and others) start locked by rank.
- Open the new mission in the editor to check it loads and any new ship is in
  open water.

Friendly AI shares the faction's `ignoreCargoSupply`, so it may also use
unlimited vehicle cargo.

Join funds are paid from faction funds, so the top-up makes them net zero for
the faction. It covers each player joining once.

## What is not verified

Do not promise these; they need an in-game test:

- `playerJoinAllowance: 200` meaning $200M (inferred from stock values).
- Whether AI respects `reserveWarheads`.
- How `ignoreCargoSupply` behaves in play.
- Whether the host's mission customization screen overrides the AI limit.

## What the script sets

| Setting | Players' faction | Enemy |
|---|---|---|
| `playerJoinAllowance` | 200 | unchanged |
| `startingBalance` | original + 200 per player | unchanged |
| `ignoreCargoSupply` | true | false |
| `AIAircraftLimit` | 6 | 6 |
| `addAIPerEnemyPlayer` / `reduceAIPerFriendlyPlayer` | 0 / 0 | 0 / 0 |
| `startingWarheads` / `reserveWarheads` | 999 / 999 | at most 2 / unchanged |
| `restrictions` | cleared | unchanged |
| `regularIncome` | unchanged | unchanged |
| Vehicle `supplies` | unchanged | unchanged |

Mission-wide: respawn on, playable in multiplayer, starting rank set, both
escalation thresholds and warhead minimum ranks 0. A `[coopify]` tag in the
description stops a second conversion.

Unit IDs: `FleetCarrier1` is the Hyperion, `AssaultCarrier1` the Annex,
`QuadVTOL1` the Tarantula, `SmallFighter1` the Vortex, `Multirole1` the Ifrit,
`VTOLTrainer1` the Vagrant.
