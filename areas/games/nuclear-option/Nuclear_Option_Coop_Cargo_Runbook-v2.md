---
uid: b73dd285-21dd-4682-b505-2a4cf143ab46
title: Nuclear_Option_Coop_Cargo_Runbook-v2
kind: runbook
source: ""
date: ""
tags: []
people: []
related: []
---
# Nuclear Option Co-Op Runbook: Unrestricted Player Cargo Loadouts & 1–2 Player Rebalancing

## Overview
This runbook explains how to configure a custom or modified co-op mission in *Nuclear Option* (Update 0.35+) so that:
1. **Human players** can pack any ground vehicle into transport aircraft (such as the **VL-49 Tarantula**, **UH-90 Ibis**, or **C-75 Mercator**) without relying on factories or faction reserves.
2. **AI pilots** are prevented from spawning unlimited vehicles.
3. **1–2 player co-op sessions** are rebalanced so enemy waves aren't oppressive and damaged airbases can be repaired mid-match.

---

## Why Separating Human & AI Behavior Matters
* **Faction-Wide Setting:** The `"Ignore inventory for cargo loadout"` toggle applies to an **entire faction** (BDF or PALA) rather than individual players.
* **AI Behavior Risk:** Since Update 0.35, AI helicopter pilots can execute airbase captures and deliver repair vehicles. If your faction has both `"Ignore inventory for cargo loadout"` enabled and active AI transport pilots, AI aircraft can pull from the unrestricted cargo pool.
* **The Solution:** You can isolate human cargo privileges using either **Method A (Zero Friendly AI Pilots)** for pure co-op, or **Method B (Reserve Buffer + Vehicle Cap)** if you want friendly AI wingmen drawing enemy aggro without draining your vehicle pool.

---

## Step 1: Load or Create Your Co-Op Mission
1. Launch *Nuclear Option* and open **Mission Editor** from the main menu.
2. Click **Load Mission** to modify an existing co-op scenario (e.g., *Escalation*, *Terminal Control*, or *Cold Front*), or click **New Mission** to start fresh.
3. Open **Mission Settings** (top toolbar) and verify:
   * **Multiplayer** is enabled.
   * Your desired faction (**BDF** or **PALA**) is marked as **Joinable**.
   * **Allow Player Respawn** is checked under **Parameters** so you and your co-op partner can re-slot after crashes or ejections.

---

## Step 2: Configure Faction Cargo & AI Isolation
Open the **Factions** settings tab (flag icon) and select the faction you and your buddy will join.

### Method A: Pure Human Co-Op (Zero Friendly AI)
Use this setup if you and your partner are the only pilots on your team (against a scaled-down enemy AI faction).
1. **Enable Unrestricted Cargo:** Check **"Ignore inventory for cargo loadout"** on your faction.
2. **Disable Friendly AI Aircraft:** Set **Active AI Aircraft** (and any per-player AI scaling) to `0` for your faction.
3. **Result:** Only human players can spawn aircraft on your team, guaranteeing that **only humans** can access the unrestricted vehicle cargo menu. Enemy AI remains unaffected on their separate faction.

### Method B: Mixed Human + Friendly AI Wingmen (Recommended for 1–2 Players)
Use this setup if you want friendly AI fighters/bombers in the sky to draw enemy aggro without letting AI transports abuse unlimited vehicles.
1. **Keep Friendly AI Wingmen Active:** Set friendly **Active AI Aircraft** to `4`–`6` so you aren't the sole target of every enemy interceptor.
2. **Use Vehicle Reserve Buffers (Prevents AI Cargo Abuse):**
   * Leave **"Ignore inventory for cargo loadout"** **unchecked** on your faction.
   * In the **Factions** tab under **Starting Supply**, manually add a large stockpile of your favorite ground vehicles (e.g., `20x AFV6`, `20x LCV25`, `15x M12 Jackknife`).
   * Set **"Vehicles to keep in reserve"** to a high buffer (e.g., `12`–`15`) so AI depots and AI pilots hold those vehicles in reserve for human players rather than deploying them automatically.
3. *(Alternative)* If you prefer keeping **"Ignore inventory for cargo loadout"** checked alongside friendly AI, open the **Restrictions** tab (prohibited sign icon) and ban transport airframes on your faction—*note: this also restricts human players from selecting banned airframes*.

---

## Step 3: Rebalance Enemy Pressure & Base Defenses (1–2 Player Co-Op)
Stock missions scale for full lobbies, which can overwhelm 1–2 human pilots. Adjust these settings in the **Mission Editor** to keep the match fair and playable:

### 1. Dial Back Enemy AI Waves & Nukes
Open the **Factions** tab and select the **opposing AI faction**:
* **Cap Enemy Aircraft:** Lower **Active AI Aircraft** to `4`–`6` (down from default 10–16+) so you aren't constantly swarmed.
* **Disable Aggressive Per-Player Scaling:** Set **Add AI Aircraft per enemy player** to `0` or `1`.
* **Slow Enemy Economy:** Reduce **Faction Regular Income** (e.g., cut by 30%–50%) so the enemy cannot immediately replace every lost jet or air defense unit.
* **Limit Enemy Nukes:** Lower **Starting Nuclear Warheads** (e.g., `0`–`2`) and delete or reduce enemy **Enrichment Plants** on the map so AI bombers don't repeatedly wipe out your airbases with tactical nukes.

### 2. Fortify Your Starting Airbases
Place additional static defenses around your primary airbases in the editor so they can survive stray cruise missiles and bombers when you're across the map:
* **Air Defense Units:** Place extra friendly **IRM-S1 SAM launchers** and **23mm AAA** emplacements around runways, fuel depots, and vehicle depots.
* **Radar Coverage:** Ensure each main airbase has a friendly **Radar Station** or **HLT Radar Truck** nearby so SAMs can engage incoming threats early.

---

## Step 4: Verify Airbase Spawn & Depot Requirements
Even with inventory restrictions disabled, your departure airbase must support ground cargo loading:
1. Click the virtual marker for your starting airbase on the editor map.
2. Confirm the airbase is assigned to **your faction** (not Neutral).
3. Ensure at least one functional **Vehicle Depot** building is linked to that airbase.
   * *Note:* Forward helipads and **Annex-class carriers** only load munitions and fuel containers—spawn at a main airbase with a Vehicle Depot to pack ground vehicles.
4. *(Optional)* Increase **Player Allocation on Join** (e.g., `$50.0m+`) and **Starting Rank** in the **Factions** tab so you and your buddy can immediately requisition the **VL-49 Tarantula** on mission start.

---

## Step 5: Mid-Match Base Healing with the M12 Jackknife
If an airbase takes heavy damage or loses key buildings during a mission, you can rebuild it mid-match using the **M12 Jackknife** combat engineering vehicle:
1. **Load M12 Jackknifes:** At any friendly airbase with a Vehicle Depot, open **Cargo Bay** -> **Manage Cargo** on your **VL-49 Tarantula** and load up to **two M12 Jackknifes** (`6 tons` each; a **UH-90 Ibis** can carry one).
2. **Deploy at Damaged Bases:** Fly to the damaged friendly airbase and air-drop (if equipped with `^` parachutes) or land to unload the Jackknifes.
3. **Autonomous Rebuilding:** M12 Jackknifes automatically patrol the airbase and reconstruct damaged or completely destroyed buildings—including **Vehicle Depots, Fuel Depots, Hangars, Revetments, Helipads, Control Towers, and SAM/AAA sites**. *(Note: Factories are the only structures that cannot be repaired.)*
4. **Stacking & Rewards:** Deploying 2–4 Jackknifes at the same base significantly speeds up reconstruction, and you earn continuous score/money ticks every 5 seconds while they repair structures.

---

## Step 6: Save & Host Your Co-Op Session
1. Open the menu in the Mission Editor and click **Save As**, giving the mission a distinct name (e.g., `Escalation_Coop_2P_Balanced`).
2. Exit to the main menu and select **Multiplayer** -> **Host**.
3. Choose your custom mission file from the mission list.

---

## Quick Troubleshooting Checklist
| Symptom | Cause | Fix |
| :--- | :--- | :--- |
| Vehicles still missing in **Manage Cargo** | Spawned at a helipad, carrier, or airbase without a Vehicle Depot | Spawn at a main faction airbase that has an intact Vehicle Depot |
| Cannot select the **VL-49 Tarantula** | Starting rank or join funds are too low | Increase **Starting Rank** and **Player Allocation on Join** in Faction Settings |
| Base was bombed and can no longer load vehicles | The airbase's **Vehicle Depot** was destroyed | Fly an **M12 Jackknife** in from another base (or slingload one) to rebuild the depot |
| Friendly AI still spawning ground vehicles | Friendly AI Aircraft count is above `0` or reserve buffer is too low | Set friendly **Active AI Aircraft** to `0` (Method A) or raise **Vehicles to keep in reserve** |
| Enemy AI is still overwhelming 1–2 players | Enemy **Active AI Aircraft** or **Faction Regular Income** is too high | Lower enemy active AI cap (`4`–`6`), cut regular income, and reduce enemy Enrichment Plants |
