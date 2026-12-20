---
uid: 549a0e95-bf0d-4f34-bc46-77fdec4db681
title: cpit-hud-sea-skimmer-setup
kind: ""
source: ""
date: ""
tags: []
people: []
related: []
---
# Nuclear Option Sea-Skimmer Setup (`cpit` + `cpit-hud`)

Follow-up steps to finish setting up the closed-loop 10 m sea-skimmer altitude hold once back at the gaming rig.

## 1. Rebuild & Install Binaries

```bash
# Rebuild/install cpit (adds AxisOffset IPC with deadman TTL)
cd ~/Git/cpit && make install

# Rebuild/install cpit-hud (adds generic HUD digit reader + axis_holds)
cd ~/Git/cpit-hud && make install
```

## 2. Capture Altimeter & VSI Regions and Extract Glyphs

While in-game in Nuclear Option (adjust `--region x,y,w,h` to frame the integer altimeter and the 0.1 m/s VSI delta):

```bash
# Capture sample screenshots showing digits 0-9, '-', and '.'
cpit-hud capture --delay-ms 3000 --region 2400,780,110,36 --out /tmp/alt.ppm
cpit-hud capture --delay-ms 3000 --region 2520,780,95,30  --out /tmp/vsi.ppm

# Slice each capture into ~/.config/cpit-hud/templates/digits/
# (Repeat with a couple of screenshots until 0.ppm..9.ppm, minus.ppm, and dot.ppm are populated)
cpit-hud extract-glyphs --in /tmp/alt.ppm --out-dir ~/.config/cpit-hud/templates/digits --labels 045
cpit-hud extract-glyphs --in /tmp/vsi.ppm --out-dir ~/.config/cpit-hud/templates/digits --labels -2.4
```

## 3. Bind Orion Pitch Switch Down in CPit

In `~/.config/cpit/profiles/nuclear-option.yaml`, map Orion pitch switch down to `signal:sea_skimmer`:

```yaml
- name: Sea-Skimmer Hold
  from: orion2.<pitch_switch_down>
  to: signal:sea_skimmer
```

## 4. Enable `axis_holds.sea_skimmer` in `cpit-hud`

Copy/uncomment the `axis_holds.sea_skimmer` block from `~/Git/cpit-hud/examples/nuclear-option.yaml` into `~/.config/cpit-hud/nuclear-option.yaml` and fill in your exact `value_region` and `rate_region` coordinates.

## 5. Verify Live Parsing & First Flight Check

1. Verify live digit + VSI parsing without sending any stick inputs:
   ```bash
   cpit-hud test --delay-ms 3000 --config ~/.config/cpit-hud/nuclear-option.yaml
   ```
2. Start `cpit-hud run --config ~/.config/cpit-hud/nuclear-option.yaml`.
3. **First flight test at ~80–90 m over open water**: flip the switch on briefly and verify pitch direction (`invert: false` vs `invert: true`). Physical stick stays live as a temporary override, and flipping the switch off (or >3 bad HUD frames / >150 m ceiling / 250 ms deadman TTL) immediately zeroes pitch.
4. Tune `flare_gain`, `kp`, `ki`, and `min_output`/`max_output` in `~/.config/cpit-hud/nuclear-option.yaml` as needed for 500–800 km/h.
