---
uid: 4a9e7c12-8b3d-4f6e-a512-9d0c3e8f1b74
title: Thrustmaster T-LCM USB Boot Reliability Runbook
kind: guide
source: "Self"
date: 2026-12-17
tags: [linux, usb, thrustmaster, tlcm, gaming, ansible, runbook]
people: []
related: []
---

# Thrustmaster T-LCM USB Boot Reliability Runbook

Use this runbook when the **Thrustmaster T-LCM Sim Pedals** (`044f:b371`) fail to connect on boot and previously required physically unplugging and replugging.

---

## Root Cause

- The pedals are connected behind a 2-tier self-powered **VIA Labs USB 2.0 hub** (`2109:2822`, topology `1-1` → `1-1.1` → `1-1.1.1`, port `1-1.1-port1`).
- Because the hub is self-powered, the pedals never lose VBUS power across shutdown/reboot and can stall during UEFI → Linux xHCI handoff, causing two failure modes in `journalctl -b -k`:
  1. **Full enumeration failure:** `device descriptor read/64, error -32`, `Device not responding to setup address` (`-71`), `unable to enumerate USB device`.
  2. **Partial enumeration / HID probe failure:** `044f:b371` appears in `lsusb`, but `usbhid 1-1.1.1:1.0: probe with driver usbhid failed with error -32` so no `/dev/input/by-id/usb-Thrustmaster_Sim_Pedals-event-if00` device is created.
  3. **Zombie enumeration:** `/dev/input/event*` is created after boot errors, but the first time an app (e.g. Steam) opens it, `usbhid` triggers `usb_reset_device()` which fails with `-71`/`-32` and disconnects the pedals.

---

## Portable Fix (Ansible)

Managed in `~/.dotfiles`:
- Playbook: `~/.dotfiles/ansible/playbooks/arch/tlcm-pedals.yaml`
- Imported automatically by `~/.dotfiles/ansible/playbooks/arch/linux-box.yaml`

What it configures:
1. **GRUB (`usbcore.old_scheme_first=1` + `usbhid.quirks=0x044f:0xb371:0x0008`)**: Added to `GRUB_CMDLINE_LINUX_DEFAULT` in `/etc/default/grub` and regenerated via `grub-mkconfig -o /boot/grub/grub.cfg` so Linux uses an 8-byte initial descriptor read first and skips `GET_REPORT` (`HID_QUIRK_NOGET`, needed on the kernel cmdline since `usbhid` is built-in on Arch).
2. **Boot-time USB port power-cycle (`tlcm-usb-reset.service`)**:
   - Installs `/usr/local/sbin/tlcm-usb-reset` and enables `/etc/systemd/system/tlcm-usb-reset.service`.
   - Always performs at least one clean post-boot power-cycle (`disable` `1` → `sleep 3` → `0`, up to 3 attempts) to clear any zombie boot state, locating `044f:b371`'s parent hub port dynamically or falling back to `1-1.1-port1` without affecting other ports on the hub.

### Apply / Re-apply (Fresh Reformat or Port Move)

```bash
ansible-playbook ~/.dotfiles/ansible/playbooks/arch/tlcm-pedals.yaml --ask-become-pass
```

If the pedals are moved to a different hub port, override `tlcm_usb_port`:

```bash
ansible-playbook ~/.dotfiles/ansible/playbooks/arch/tlcm-pedals.yaml --ask-become-pass -e tlcm_usb_port=1-1.1-port2
```

---

## Verification & Manual Reset

Check boot service logs:

```bash
journalctl -b -u tlcm-usb-reset.service
```

Confirm kernel parameter and input device:

```bash
cat /proc/cmdline | grep old_scheme_first
ls -l /dev/input/by-id/usb-Thrustmaster_Sim_Pedals-event-if00
```

Manual one-off software replug (without touching cables):

```bash
sudo /usr/local/sbin/tlcm-usb-reset
```

Or force a port power-cycle directly:

```bash
sudo bash -c 'echo 1 > /sys/bus/usb/devices/1-1.1/1-1.1:1.0/1-1.1-port1/disable && sleep 3 && echo 0 > /sys/bus/usb/devices/1-1.1/1-1.1:1.0/1-1.1-port1/disable'
```
