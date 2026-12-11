---
uid: 7c4e2b91-5d1a-4e8f-9a3b-2e6f1c8d4a02
title: MoltenGamepad Input Permissions Runbook
kind: guide
source: "Self"
date: 2026-12-10
tags: [linux, moltengamepad, udev, hotas, gaming, runbook]
people: []
related: []
---

# MoltenGamepad Input Permissions Runbook

Use this runbook when `moltengamepad` logs `open subdevice: Permission denied` or fails to hide raw `/dev/input/js*` devices with `exclusive = "true"` and `change_permissions = "true"`.

---

## Root Cause

- Physical input devices under `/dev/input/event*` default to `root:input` (`0660`).
- Devices classified as joysticks usually receive a systemd `uaccess` ACL (`user:tylerkilburn:rw-`), but pedals, mice, and some HID devices (such as Thrustmaster T-LCM pedals) do not.
- MoltenGamepad's `change_permissions = "true"` option also requires the current user to **own** the device node (not just have ACL/group read access) in order to `chmod 000` raw `/dev/input/event*` and `/dev/input/js*` nodes while grabbed exclusively.

---

## 1. Identify Device Event Nodes & USB IDs

List connected input devices by ID:
```bash
ls -la /dev/input/by-id/
```

Check permissions and ACLs on a target `eventNN` node:
```bash
ls -la /dev/input/eventNN
getfacl /dev/input/eventNN
```

Look up the USB `idVendor` and `idProduct` for any device:
```bash
udevadm info -q property -n /dev/input/eventNN | grep -E 'ID_VENDOR_ID|ID_MODEL_ID|ID_MODEL=|DEVNAME'
```

### Known Hardware IDs

| Device | `idVendor` | `idProduct` |
| --- | --- | --- |
| Thrustmaster T-LCM Sim Pedals | `044f` | `b371` |
| VKB Gladiator EVO R | `231d` | `0200` |
| Winwing Orion Throttle Base II + F-18 Handle | `4098` | `be62` |

---

## 2. Create the udev Rule (Recommended — No Logout Required)

Create `/etc/udev/rules.d/99-moltengamepad-devices.rules` and reload udev:

```bash
sudo tee /etc/udev/rules.d/99-moltengamepad-devices.rules > /dev/null <<'EOF'
# Thrustmaster T-LCM Sim Pedals
SUBSYSTEM=="input", ATTRS{idVendor}=="044f", ATTRS{idProduct}=="b371", OWNER="tylerkilburn", MODE="0660", TAG+="uaccess"
# VKB Gladiator EVO R
SUBSYSTEM=="input", ATTRS{idVendor}=="231d", ATTRS{idProduct}=="0200", OWNER="tylerkilburn", MODE="0660", TAG+="uaccess"
# Winwing Orion Throttle Base II + F18 Handle
SUBSYSTEM=="input", ATTRS{idVendor}=="4098", ATTRS{idProduct}=="be62", OWNER="tylerkilburn", MODE="0660", TAG+="uaccess"
EOF

sudo udevadm control --reload-rules && sudo udevadm trigger --subsystem-match=input
```

---

## 3. Alternative: Add User to the `input` Group

Grants read/write access to all `/dev/input/event*` devices (requires logging out and back in; does not grant ownership for `change_permissions = "true"`):

```bash
sudo usermod -aG input tylerkilburn
```

---

## 4. Verify

Confirm ownership/permissions on the physical device nodes:
```bash
ls -la /dev/input/by-id/
```

Confirm which `eventNN` / `jsN` nodes MoltenGamepad's virtual devices are using:
```bash
awk -v RS='' '/Molten/' /proc/bus/input/devices
```
