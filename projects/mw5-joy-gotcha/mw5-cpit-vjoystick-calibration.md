---
uid: f8fbb1c0-4bca-41b0-bd34-410975ee6ad5
title: mw5-cpit-vjoystick-calibration
kind: ""
source: ""
date: ""
tags: []
people: []
related: []
---

# MechWarrior 5: Mercenaries — CPit V-Joystick Calibration & Proton/UE4 Root Cause

**Date:** 2026-12-17  
**Environment:** Arch Linux + Proton Experimental + Steam + `cpit` (`CPit V-Joystick`, `VID: 0x1D6B`, `PID: 0xC003`)  
**Hardware:** VKB Gladiator EVO R (`vkb_right`), VKB Gladiator EVO L (`vkb_left`), Thrustmaster T-LCM Pedals (`tlcm`)

---

## Executive Summary & Root Cause

Getting a virtual `uinput` joystick working cleanly in **MechWarrior 5: Mercenaries (UE4)** under **Wine/Proton** has a notorious "cannot find center / jumps hard left or right / reverses on hard pull" bug. Through systematic single-axis testing and live kernel `evdev` inspection, we isolated the exact root cause:

1. **Wine `winebus.sys` always rescales any Linux `uinput` axis `[min..max]` internally to signed 16-bit `[-32768..+32767]`**, regardless of whether `uinput` declares `-32767..32767`, `0..65535`, or `0..32767`.
2. **UE4's `RawInput` plugin (used by MW5) reads that signed 16-bit value as unsigned `0..65535` normalized to `[0.0..1.0]`**:
   - `0%..49.99%` of `[min..max]` → signed `-32768..-1` (`0x8000..0xFFFF`) → **`0.50..1.00`** (instantaneous jump from `0.0` to `1.0` across center `0`!)
   - `50%..100%` of `[min..max]` → signed `0..+32767` (`0x0000..0x7FFF`) → **`0.00..0.50`** (completely smooth, monotonic, **zero wraparound**)
3. **The Fix:**
   - Keep `CPit V-Joystick` on its standard signed range (`-32767..32767`), and map every MW5 axis in `cpit` to **`out_min: 0, out_max: 32767`** (strictly the upper half `50%..100%`, centered at `16384`).
   - UE4 receives **`0.00..0.50` centered at `0.25`** with zero wraparound.
   - Set **`Offset=-0.25`** in `HOTASMappings.Remap` so center evaluates to exact `0.00` (range `-0.25..+0.25`).
   - Set **`Scale=2.000000`** on `JoystickThrottle` (and `JoystickLegRotation`) in `GameUserSettings.ini` to restore full `100%` forward/reverse throttle (MW5 already defaults `JoystickLookVertical` to `Scale=2.0` and `JoystickLookHorizontal` to `Scale=3.0`).

---

## Hardware Notes Captured

### Thrustmaster T-LCM Pedals (`~/.gamefiles/cpit/devices/tlcm.yaml`)

Physical layout (left to right), live-verified in MW5:

- **Left pedal (Clutch):** `ABS_Y` → alias `clutch` _(legacy alias `right` kept for backwards compatibility with `nuclear-option.yaml`)_
- **Middle pedal (Brake, load-cell):** `ABS_Z` → alias `brake`
- **Right pedal (Gas / Accelerator):** `ABS_X` → alias `gas` _(legacy alias `left` kept for backwards compatibility)_

### VKB Gladiator EVO R & L

- `vkb_right.yaml`: Documented firmware is **100% linear with zero hardware deadzone**; `cpit` owns all deadzones and curves.
- `vkb_left.yaml`: Added missing `vendor: 0x231d` and `product: 0x0201` so `cpit launch` automatically adds the raw left stick to `SDL_GAMECONTROLLER_IGNORE_DEVICES` (preventing Wine/Proton from seeing both the physical stick and `CPit V-Joystick`).

---

## Final Working Configuration

### 1. Steam Settings (App ID `784080`)

- **Launch Options:** `$HOME/bin/cpit launch -- %command%`
- **Controller:** Override → **Disable Steam Input**

### 2. CPit Profile (`~/.gamefiles/cpit/profiles/mw5.yaml`)

```yaml
virtual_devices:
  keyboard: true
  mouse: true
  joystick: true
  gamepad: false

maps:
  - name: Torso Yaw (Right Stick X)
    from: vkb_right.x
    to:
      axis_to_axis:
        { out: joy_axis:ABS_X, deadzone: 0.02, out_min: 0, out_max: 32767 }

  - name: Torso Pitch (Right Stick Y)
    from: vkb_right.y
    to:
      axis_to_axis:
        { out: joy_axis:ABS_Y, deadzone: 0.02, out_min: 0, out_max: 32767 }

  - name: Leg Turn (Left Stick X)
    from: vkb_left.x
    to:
      axis_to_axis:
        {
          out: joy_axis:ABS_RZ,
          invert: true,
          deadzone: 0.02,
          out_min: 0,
          out_max: 32767,
        }

  - name: Throttle (Brake = Reverse, Gas = Forward)
    neg: tlcm.brake
    pos: tlcm.gas
    to:
      combined_axis:
        { out: joy_axis:ABS_Z, deadzone: 0.02, out_min: 0, out_max: 32767 }
```

### 3. MW5 HOTAS Remap (`~/.gamefiles/mw5-mercs/SavedHOTAS/HOTASMappings.Remap`)

Symlinked to `/mnt/gaming/SteamLibrary/steamapps/compatdata/784080/pfx/drive_c/users/steamuser/AppData/Local/MW5Mercs/Saved/SavedHOTAS/HOTASMappings.Remap`:

```text
START_BIND
NAME: CPit V-Joystick
VID: 0x1D6B
PID: 0xC003

AXIS: InAxis=HOTAS_XAxis, OutAxis=Joystick_Axis1, Invert=FALSE, Offset=-0.25, DeadZoneMin=-0.01, DeadZoneMax=0.01, MapToDeadZone=FALSE
AXIS: InAxis=HOTAS_YAxis, OutAxis=Joystick_Axis2, Invert=FALSE, Offset=-0.25, DeadZoneMin=-0.01, DeadZoneMax=0.01, MapToDeadZone=FALSE
AXIS: InAxis=HOTAS_RZAxis, OutAxis=Joystick_Axis3, Invert=FALSE, Offset=-0.25, DeadZoneMin=-0.01, DeadZoneMax=0.01, MapToDeadZone=FALSE
AXIS: InAxis=HOTAS_ZAxis, OutAxis=Throttle_Axis1, Invert=FALSE, Offset=-0.25, DeadZoneMin=-0.01, DeadZoneMax=0.01, MapToDeadZone=FALSE
```

### 4. MW5 `GameUserSettings.ini`

Located at `/mnt/gaming/SteamLibrary/steamapps/compatdata/784080/pfx/drive_c/users/steamuser/AppData/Local/MW5Mercs/Saved/Config/WindowsNoEditor/GameUserSettings.ini`:

```ini
InputTypeToAxisKeyList=(AxisName="JoystickThrottle",Scale=2.000000,Key=Throttle_Axis1)
InputTypeToAxisKeyList=(AxisName="JoystickLookVertical",Scale=2.000000,Key=Joystick_Axis2)
InputTypeToAxisKeyList=(AxisName="JoystickLookHorizontal",Scale=3.000000,Key=Joystick_Axis1)
InputTypeToAxisKeyList=(AxisName="JoystickLegRotation",Scale=2.000000,Key=Joystick_Axis3)
```

_(Note: Edit only while MW5 is closed, and avoid re-selecting the Throttle dropdown in-game so MW5 does not reset `Scale=2.000000` back to `1.0`.)_

---

## Test Case Log (All 9 Runs)

| Test   | Configuration Tested                                                                                                                                        | Observed Result                                                                                                                                                                               | Diagnosis / Outcome                                                                                                                                         |
| :----- | :---------------------------------------------------------------------------------------------------------------------------------------------------------- | :-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | :---------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **#1** | `vkb_right.x` (`-32767..32767`), `Offset=-0.5`, `DZ=±0.05`, `MapToDeadZone=TRUE`                                                                            | MW5 detected `CPit V-Joystick`. Neutral twisted left; pulling right stayed pegged left; pulling left twisted right.                                                                           | Raw neutral `< 0.5`; axis appeared inverted.                                                                                                                |
| **#2** | `vkb_right.x` (`invert: true`), `Offset=0.0`                                                                                                                | Neutral hugged hard right; full X travel could never twist left.                                                                                                                              | Proved raw value from Wine/UE4 is strictly `>= 0.0` and neutral is between `0.0` and `0.5`. Kernel `evdev` verified `CPit V-Joystick` was at exact `val=0`. |
| **#3** | `vkb_right.x`, `Offset=-0.25`, `DZ=±0.05`, `MapToDeadZone=FALSE`                                                                                            | Close to center, but erratic/drifting near neutral.                                                                                                                                           | Needed larger deadzone test to see behavior around `0`.                                                                                                     |
| **#4** | `vkb_right.x`, `Offset=-0.25`, `DZ=±0.10`, `MapToDeadZone=FALSE`                                                                                            | Jumped hard left/right on smallest nudge; hard pull left reversed twist to right.                                                                                                             | **Root cause discovered:** 16-bit signed-to-unsigned wraparound at `0` (`-1` → `65535` = `1.0`, `-32767` → `32769` = `0.5`).                                |
| **#5** | `vkb_right.x` live hot-reload with **`out_min: 0, out_max: 32767`**, `Offset=-0.25`                                                                         | **PASS!** Dead-still center, smooth left/right twisting, full speed vs mouse, zero wraparound.                                                                                                | Staying strictly non-negative (`0..32767`) eliminates wraparound; center `16384/65535 = 0.25` aligns with `Offset=-0.25`.                                   |
| **#6** | All 4 axes rolled out with `out_min: 0, out_max: 32767`, `Offset=-0.25`, `DZ=±0.01`                                                                         | `vkb_right` X/Y **PASS (flawless)**; `vkb_left` X **PASS** (after `invert: true`); `tlcm` pedals worked after fixing `gas=ABS_X`/`clutch=ABS_Y`, but capped at **50% forward / 50% reverse**. | Confirmed `0..32767` inside `-32767..32767` is half-scale (`±0.25`), which caps `Throttle_Axis1` at 50% when `Scale=1.0`.                                   |
| **#7** | `cpit` experiment: `uinput` `min=0, max=65535` (center `32768`), `Offset=-0.5`                                                                              | **FAIL** — all axes pegged positive at neutral.                                                                                                                                               | `32768` (`0x8000`) sets bit 15 (sign bit) in Wine/HID.                                                                                                      |
| **#8** | `cpit` experiment: `uinput` `min=0, max=32767` (center `16384`), `Offset=-0.5`                                                                              | **FAIL** — X-axis stuck right across full range.                                                                                                                                              | **Proved** Wine `winebus.sys` always rescales `[min..max]` to signed `[-32768..32767]` regardless of declared `uinput` bounds. Reverted `cpit` experiment.  |
| **#9** | Signed `CPit V-Joystick` + `out_min: 0, out_max: 32767` + `Offset=-0.25` + `GameUserSettings.ini` `JoystickThrottle`/`JoystickLegRotation` `Scale=2.000000` | **ALL 4 AXES PASS!** Throttle hits 0% at rest, 100% forward, 100% reverse; torso X/Y and leg turn all smooth and centered.                                                                    | **Final production setup.**                                                                                                                                 |

---

## Key Operational Tips

- **Live tuning with zero MW5 restarts:** Keep `HOTASMappings.Remap` fixed (`Invert=FALSE, Offset=-0.25, DeadZoneMin=-0.01, DeadZoneMax=0.01, MapToDeadZone=FALSE`) and do all `invert`, `deadzone`, and response curve (`curve` / `cubic` / `points`) tuning in `~/.gamefiles/cpit/profiles/mw5.yaml` (`cpit` hot-reloads live while MW5 is running).
- **Initial axis center:** Give sticks and pedals a quick tap on drop-in so `cpit` emits the `16384` center value on each axis.
- **Calibration log in repo:** `~/.gamefiles/mw5-mercs/hotas-calibration-log.md`.

---

## General Guide & Gotchas for Other Linux / Proton Setups (Reddit-Friendly)

Even if you're not using `cpit` or VKB/T-LCM hardware (e.g., you're using Virpil, WinWing, Thrustmaster, Logitech, `moltengamepad`, `input-remapper`, or another `uinput` virtual joystick), the same Wine/Proton + UE4 mechanics apply.

### 1. How to Tell If You're Hitting the 16-bit Signed/Unsigned Wraparound Bug

You are almost certainly hitting this bug if:

- Your mech's torso or legs pull hard to one side at neutral,
- The **smallest nudge** around center snaps the axis full left or full right, and/or
- Pulling **hard** in one direction suddenly reverses the direction of movement.

**Why:** Wine's `winebus.sys` rescales Linux `uinput` axes to signed 16-bit (`-32768..+32767`), while MW5's UE4 RawInput reads them as unsigned 16-bit (`0..65535`). Crossing `0` jumps instantaneously between `0x0000` (`0.0`) and `0xFFFF` (`1.0`).

**The universal workaround for any `uinput` virtual joystick:**

1. Restrict your virtual joystick output to the **upper half** of its axis range (`0..32767`, centered at `16384` on a `-32767..32767` device). That maps cleanly to `0.00..0.50` (center `0.25`) with **zero wraparound**.
2. Set `Offset=-0.25` (and `Invert=FALSE`) in `HOTASMappings.Remap`.
3. Because using the upper half halves the raw deflection (`±0.25` instead of `±0.50`), set `Scale=2.000000` on `JoystickThrottle` (and `JoystickLegRotation` if leg turn feels half-speed) in `GameUserSettings.ini`.

_(If you're using a **physical** USB stick directly without a virtual joystick, most physical HID descriptors report unsigned ranges natively and will typically use `Offset=-0.5`—test with the 3-step method below.)_

### 2. Finding Your VID/PID & Prefix Paths on Linux

- **Proton `HOTASMappings.Remap` path:**  
  `<SteamLibrary>/steamapps/compatdata/784080/pfx/drive_c/users/steamuser/AppData/Local/MW5Mercs/Saved/SavedHOTAS/HOTASMappings.Remap`
- **Proton `GameUserSettings.ini` path:**  
  `<SteamLibrary>/steamapps/compatdata/784080/pfx/drive_c/users/steamuser/AppData/Local/MW5Mercs/Saved/Config/WindowsNoEditor/GameUserSettings.ini`
- **VID/PID for physical USB devices:** Run `lsusb` (format `ID VVVV:PPPP` → `VID: 0xVVVV`, `PID: 0xPPPP`).
- **VID/PID for virtual (`uinput`) devices:** Virtual devices don't appear in `lsusb`. Check `/proc/bus/input/devices` instead:
  ```bash
  grep -B1 -A4 -i "joystick\|vkb\|virpil\|thrustmaster" /proc/bus/input/devices
  ```
- **Verify your Linux kernel axis values before blaming MW5:** Use `evtest` (or `jstest`) to confirm your stick/virtual joystick is actually centered at rest before debugging `HOTASMappings.Remap`.

### 3. Top MW5 + Proton Gotchas That Waste Hours

1. **Disable Steam Input per-game:** Steam → MW5 → Properties → Controller → **Disable Steam Input**. Leaving it enabled causes ghost inputs or completely breaks DirectInput / `HOTASMappings.Remap`.
2. **Hide raw devices when using a virtual joystick:** Set `SDL_GAMECONTROLLER_IGNORE_DEVICES=0xVVVV/0xPPPP,...` in Steam Launch Options (or let `cpit launch` inject it automatically) so Wine doesn't expose both your physical sticks and your virtual stick to MW5.
3. **The in-game dropdown list is static:** MW5 always shows `Joystick Axis 1..5` and `Throttle Axis 1..5` even with zero controllers connected. You must drop into Instant Action to verify actual movement.
4. **Troubleshoot ONE axis at a time:** Park every other axis dropdown on an unmapped dummy slot (like `Joystick Axis 5`) so you're never debugging two axes fighting each other.
5. **Never mix `Invert=TRUE` with `Offset` in `HOTASMappings.Remap`:** MW5's `Invert` interacts inconsistently with `Offset` sign. Leave `Invert=FALSE` in `HOTASMappings.Remap` and handle inversion in your remapper or MW5's in-game invert toggle.
6. **Keep `HOTASMappings.Remap` minimal:** MW5 only reads `HOTASMappings.Remap` on game startup. Once centering works, keep `DeadZoneMin=-0.01, DeadZoneMax=0.01, MapToDeadZone=FALSE` and do all deadzones, curves, and inversions in your Linux remapper (which can hot-reload live without restarting MW5).
7. **Close MW5 before editing `GameUserSettings.ini`:** MW5 overwrites `GameUserSettings.ini` on exit. Also avoid re-selecting a `Scale=2.0` axis dropdown in-game afterward, as MW5 may reset `Scale` back to `1.0`.
8. **Don't trust pedal `ABS_X/Y/Z` labels blindly:** Verify each pedal live—for example, Thrustmaster T-LCM maps `ABS_X` = Gas (right), `ABS_Y` = Clutch (left), `ABS_Z` = Brake (middle).
9. **Quick 3-step offset binary search (for any unknown stick):**
   - Start with `Offset=0.0, Invert=FALSE, MapToDeadZone=FALSE`.
   - If neutral pulls hard right and full travel never goes left → raw range is `[0..1]`; try `Offset=-0.5`.
   - If `Offset=-0.5` pulls hard left and `Offset=0.0` pulls hard right → neutral is between `0.0` and `0.5` (classic sign of the `0..32767` / wraparound issue above; test `Offset=-0.25` and check for wraparound at center).
