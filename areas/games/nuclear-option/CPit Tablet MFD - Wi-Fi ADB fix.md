---
uid: 08ece40d-c773-489d-aa36-fcfb2f27d35e
title: CPit Tablet MFD - Wi-Fi ADB fix
kind: fact
source: agent
date: 2026-12-22
tags: []
people: []
related: []
---
# CPit tablet MFD (Nuclear Option)

Fire tablet (model KFMAWI) running Fully Kiosk, at `192.168.0.26`.

## Files of interest
- `~/.gamefiles/cpit/profiles/nuclear-option.yaml` (line 15): starts the companion script
- `~/.config/cpit/profiles/nuclear-option.yaml`: same line
- `~/bin/cpit-tablet-mfd`: wakes the tablet on game start, sleeps it on exit (ADB port 5555)

## Symptom
Tablet no longer powers down. The journal shows
`[cpit-tablet-mfd] Warning: tablet 192.168.0.26:5555 unreachable (skipping)`
and `adb connect` returns `Connection refused`, though ping works.

## Fix
Wi-Fi ADB was off (likely a tablet reboot or update). Plug the tablet into the PC over USB, then:

```sh
adb tcpip 5555
adb connect 192.168.0.26:5555
```

Unplug and put it back on its charger. Repeat after a reboot.

## Test
```sh
adb -s 192.168.0.26:5555 shell input keyevent KEYCODE_SLEEP
```

Manual sleep worked on 2026-12-22. The full game launch and quit cycle has not been tested.
