---
uid: 4a9e7c12-8b3d-4f6e-a512-9d0c3e8f1b74
title: Thrustmaster T-LCM USB Boot Reliability Runbook
kind: guide
source: "Self"
date: 2026-12-21
tags: [linux, usb, thrustmaster, tlcm, gaming, ansible, runbook]
people: []
related: []
---

# Thrustmaster T-LCM USB Boot Reliability Runbook

Use this runbook when setting up or troubleshooting the **Thrustmaster T-LCM Sim Pedals** (`044f:b371`) on Arch Linux so they enumerate reliably on boot and never stall while idle.

---

## Root Cause

1. **Idle polling stall (`HID_QUIRK_ALWAYS_POLL` missing by default):**
   - Unlike Windows (`hidusb.sys`), which continuously polls HID joysticks from boot, Linux `usbhid` stops polling a joystick's Interrupt IN endpoint as soon as `udev` closes it during boot.
   - Left unpolled (or suspended via USB runtime autosuspend), the T-LCM firmware goes unresponsive on its own. Once its MCU locks up, ATX `+5VSB` standby power keeps the frozen MCU energized across warm reboots, causing subsequent boots to fail with `device descriptor read/64, error -32` (`-EPIPE`) and `Device not responding to setup address` (`-71` / `-EPROTO`).
2. **Aggressive Linux enumeration & `GET_REPORT` queries:**
   - Linux defaults to a 64-byte initial descriptor read before `SET_ADDRESS` (`old_scheme_first=N`), sends back-to-back EP0 control transfers without pacing, and queries `HID_REQ_GET_REPORT` during `usbhid` initialization—all of which can stall the T-LCM's full-speed USB controller.
3. **Why sysfs `portX/disable` cannot unfreeze a locked MCU on motherboard port `1-5.4`:**
   - The pedals are connected to motherboard USB 2.0 port `1-5.4` (onboard Genesys Logic `05e3:0608` hub, `usb1-port5` `hardwired`).
   - Linux's sysfs `portX/disable` only clears `PORT_ENABLE` (data lines), **not `PORT_POWER` (5V VBUS)**, and motherboard USB ports wire +5V VBUS directly to `+5VSB` without per-port power-switching MOSFETs. Preventing the MCU from stalling in the first place (plus enabling **ErP Ready** in BIOS so full shutdowns drop `+5VSB`) is therefore essential.

---

## Portable Fix (Ansible)

Managed in `~/.dotfiles`:
- Playbook: `~/.dotfiles/ansible/playbooks/arch/tlcm-pedals.yaml`
- Imported automatically by `~/.dotfiles/ansible/playbooks/arch/linux-box.yaml`

What it configures:
1. **GRUB Kernel Parameters (`/etc/default/grub` → `GRUB_CMDLINE_LINUX_DEFAULT`)** *(required on kernel cmdline since `CONFIG_USB=y` and `CONFIG_USB_HID=y` are built-in on Arch)*:
   - `usbcore.old_scheme_first=1`: Uses Windows-style 8-byte initial descriptor read before `SET_ADDRESS`.
   - `usbcore.quirks=044f:b371:gn`: Enables `USB_QUIRK_DELAY_INIT` (`g`) and `USB_QUIRK_DELAY_CTRL_MSG` (`n`) to pace control transfers during enumeration.
   - `usbhid.quirks=0x044f:0xb371:0x0408`: Combines `HID_QUIRK_ALWAYS_POLL` (`0x0400`, polls Interrupt IN continuously from boot like Windows) and `HID_QUIRK_NOGET` (`0x0008`, skips `GET_REPORT` queries).
2. **Immediate Runtime `usbcore` Parameters**:
   - Writes `Y` to `/sys/module/usbcore/parameters/old_scheme_first` and `044f:b371:gn` to `/sys/module/usbcore/parameters/quirks` for the active session.
3. **udev Rules (`/etc/udev/rules.d/71-tlcm-pedals.rules`)**:
   - Forces `ATTR{power/control}="on"` on `044f:b371` to disable USB runtime autosuspend.
   - Sets `ID_INPUT_JOYSTICK="1"`, clears `ID_INPUT_ACCELEROMETER=""` (for 3-axis / 0-button pedals), and applies `TAG+="uaccess"` before `73-seat-late.rules` on both `input` and `hidraw`.

### Apply / Re-apply

```bash
ansible-playbook ~/.dotfiles/ansible/playbooks/arch/tlcm-pedals.yaml --ask-become-pass
```

---

## Verification & Recovery

Confirm kernel parameters, USB power state, and input device permissions:

```bash
cat /proc/cmdline
lsusb | rg -i 044f
ls -l /dev/input/by-id/usb-Thrustmaster_Sim_Pedals-event-if00
getfacl /dev/input/by-id/usb-Thrustmaster_Sim_Pedals-event-if00
```

Check runtime USB autosuspend state (should report `on` / `active`):

```bash
head -n 1 /sys/bus/usb/devices/1-5.4/power/{control,runtime_status}
```

### If the MCU Ever Locks Up Pre-Boot (`error -32` / `error -71`)

Because motherboard USB ports keep `+5VSB` live across warm reboots:
- **Unplug the T-LCM USB cable for ~3–5 seconds** and plug it back in, **or**
- Shut down and flip the PSU switch off for ~5 seconds (or enable **ErP Ready** in MSI BIOS so normal shutdowns cut `+5VSB` automatically).
