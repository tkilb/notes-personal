#!/usr/bin/env python3
"""Turn a Nuclear Option mission into a 1-2 player co-op copy. See SKILL.md."""
import argparse
import copy
import json
import sys
from pathlib import Path

MARKER = "[coopify]"
JOIN_FUNDS = 200.0
AI_AIRCRAFT = 6
FACTIONS = ("Boscali", "Primeva")
CARRIERS = {"hyperion": ["FleetCarrier1"], "pair": ["FleetCarrier1", "AssaultCarrier1"], "none": []}
OUTCOME_KEYS = (
    "ignoreCargoSupply", "aiAircraftLimit", "addAIPerEnemyPlayer",
    "reduceAIPerFriendlyPlayer", "preventJoin", "warheadsReserve",
    "playerJoinAllowance", "regularIncome",
)


class Refused(Exception):
    pass


class Changes(list):
    def set(self, obj, key, new, label):
        old = obj.get(key)
        if old != new:
            self.append((f"{label}.{key}", old, new))
            obj[key] = new


def place_carriers(mission, faction, types, position, changes):
    ships = mission.setdefault("ships", [])
    owned = {s["type"] for s in ships if s["faction"] == faction}
    missing = [t for t in types if t not in owned]
    if not missing:
        return []
    friendly = [s for s in ships if s["faction"] == faction]
    # Prefer a large ship as the anchor: it is certainly in deep water.
    friendly.sort(key=lambda s: ("Carrier" not in s["type"], s["type"] != "Destroyer1"))
    if position:
        base = {"x": position[0], "y": 5.0, "z": position[1]}
    elif friendly:
        base = dict(friendly[0]["globalPosition"])
    else:
        raise Refused(f"{faction} has no ship to anchor to; pass --carrier-pos {faction} X Z (deep water)")

    used = {u.get("UniqueName") for v in mission.values() if isinstance(v, list)
            for u in v if isinstance(u, dict)}
    added = []
    for i, ship_type in enumerate(missing):
        n = 1
        while f"{ship_type}_coop{n}" in used:
            n += 1
        name = f"{ship_type}_coop{n}"
        used.add(name)
        offset = 1000.0 * (i if position else i + 1)
        ship = {
            "type": ship_type,
            "faction": faction,
            "UniqueName": name,
            "globalPosition": {"x": base["x"] + offset, "y": base["y"], "z": base["z"]},
            "rotation": copy.deepcopy(friendly[0]["rotation"]) if friendly else {"x": 0.0, "y": 0.0, "z": 0.0, "w": 1.0},
            "CaptureStrength": {"IsOverride": False, "Value": 0.0},
            "CaptureDefense": {"IsOverride": False, "Value": 0.0},
            "holdPosition": True,
            "skill": 1.0,
            "waypoints": [],
        }
        ships.append(ship)
        pos = ship["globalPosition"]
        changes.append((f"ships.{name}", None, f"{faction} at x={pos['x']:.0f} z={pos['z']:.0f}"))
        added.append(name)
    return added


def convert(mission, faction="Boscali", rank=1, carrier="none", enemy_carriers=False, positions=None, players=2):
    """Edit the mission in place. Returns (changes, warnings)."""
    positions = positions or {}
    if mission.get("JsonVersion") != 6:
        raise Refused(f"JsonVersion {mission.get('JsonVersion')} is not 6; open and re-save it in the mission editor")
    settings = mission["missionSettings"]
    if MARKER in settings.get("description", ""):
        raise Refused("this mission was already converted; run against the original")
    by_name = {f["factionName"]: f for f in mission["factions"]}
    if faction not in by_name:
        raise Refused(f"no faction {faction!r}; mission has {sorted(by_name)}")

    changes, warnings = Changes(), []
    for key, value in (
        ("allowRespawn", True),
        ("playerStartingRank", rank),
        ("nuclearEscalationThreshold", 0.0),
        ("strategicEscalationThreshold", 0.0),
        ("minRankTacticalWarhead", 0),
        ("minRankStrategicWarhead", 0),
    ):
        changes.set(settings, key, value, "missionSettings")
    if "Multiplayer" not in settings.get("playerMode", ""):
        changes.set(settings, "playerMode", "SingleAndMultiplayer", "missionSettings")

    for name, f in by_name.items():
        # Same AI count on both sides, whatever the number of players.
        for key, value in (
            ("AIAircraftLimit", AI_AIRCRAFT),
            ("addAIPerEnemyPlayer", 0.0),
            ("reduceAIPerFriendlyPlayer", 0.0),
        ):
            changes.set(f, key, value, name)
        if name == faction:
            for key, value in (
                ("preventJoin", False),
                ("playerJoinAllowance", JOIN_FUNDS),
                # Join funds are paid out of faction funds; put them back.
                ("startingBalance", f.get("startingBalance", 0.0) + JOIN_FUNDS * players),
                ("ignoreCargoSupply", True),
                ("startingWarheads", 999),
                ("reserveWarheads", 999),
                ("restrictions", {"aircraft": [], "weapons": []}),
            ):
                changes.set(f, key, value, name)
        else:
            # Caps only lower a value, so a gentler mission stays gentle.
            changes.set(f, "ignoreCargoSupply", False, name)
            changes.set(f, "startingWarheads", min(f.get("startingWarheads", 2), 2), name)

    targets = [faction] + ([n for n in by_name if n != faction] if enemy_carriers else [])
    for name in targets:
        added = place_carriers(mission, name, CARRIERS[carrier], positions.get(name), changes)
        if added:
            warnings.append(f"check in the mission editor that {', '.join(added)} sit in open water")

    for outcome in mission.get("outcomes", []):
        if outcome.get("Type") != "ModifyFaction":
            continue
        hit = [k for k in OUTCOME_KEYS if outcome.get(k, {}).get("IsOverride")]
        if hit:
            warnings.append(f"outcome {outcome.get('UniqueName')!r} changes {', '.join(hit)} during play")

    settings["description"] = f"{settings.get('description', '')} {MARKER}".strip()
    return changes, warnings


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("mission", type=Path)
    p.add_argument("--faction", choices=FACTIONS, default="Boscali")
    p.add_argument("--rank", type=int, default=1)
    p.add_argument("--players", type=int, choices=(1, 2), default=2)
    p.add_argument("--carrier", choices=CARRIERS, default="none")
    p.add_argument("--enemy-carriers", action="store_true")
    p.add_argument("--carrier-pos", nargs=3, action="append", default=[], metavar=("FACTION", "X", "Z"))
    p.add_argument("--name", help="new mission name (default: <original>_Coop)")
    p.add_argument("--dry-run", action="store_true")
    a = p.parse_args(argv)

    try:
        mission = json.loads(a.mission.read_text(encoding="utf-8-sig"))
        positions = {f: (float(x), float(z)) for f, x, z in a.carrier_pos}
        changes, warnings = convert(mission, a.faction, a.rank, a.carrier, a.enemy_carriers, positions, a.players)
        name = a.name or f"{a.mission.stem}_Coop"
        folder = a.mission.resolve().parent.parent / name
        if not a.dry_run:
            if folder.exists():
                raise Refused(f"{folder} already exists; pick another --name")
            folder.mkdir()
            (folder / f"{name}.json").write_text(json.dumps(mission, indent=2), encoding="utf-8")
            meta = a.mission.parent / "meta.json"
            if meta.exists():
                data = json.loads(meta.read_text(encoding="utf-8-sig"))
                for key in ("name", "Name"):
                    if key in data:
                        data[key] = name
                (folder / "meta.json").write_text(json.dumps(data, indent=2), encoding="utf-8")
    except (Refused, OSError, ValueError, KeyError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 1

    print("| Setting / Entity | Old Value | New Value |\n|---|---|---|")
    for label, old, new in changes:
        print(f"| {label} | {json.dumps(old)} | {json.dumps(new)} |")
    for w in warnings:
        print(f"warning: {w}")
    print("dry run, nothing written" if a.dry_run else f"wrote {folder}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
