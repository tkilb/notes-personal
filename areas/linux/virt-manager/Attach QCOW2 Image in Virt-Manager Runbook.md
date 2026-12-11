---
uid: d8a3f6c2-4b71-4e95-8c1a-9f2e5b4d7a13
title: Attach QCOW2 Image in Virt-Manager Runbook
kind: guide
source: "Self"
date: 2026-12-11
tags: [linux, libvirt, qemu, kvm, virt-manager, qcow2, runbook]
people: []
related: []
---

# Attach QCOW2 Image in Virt-Manager Runbook

Use this runbook to import an existing `.qcow2` disk image as a **new VM** or attach it as an **additional disk on an existing VM** in `virt-manager` / `libvirt`.

---

## 1. First-Time Libvirt Setup (One-Time)

Skip this section if `virt-manager` already connects to `QEMU/KVM` and your `default` pool and network are active.

### Install Desktop QEMU Modules (Arch Linux)

> **Gotcha:** `qemu-base` omits optional modules like `qemu-hw-usb-host`, causing errors such as `'usb-host' is not a valid device model name` when passing through USB devices (or missing SPICE/audio modules). Install `qemu-desktop` (which replaces `qemu-base`) and restart `libvirtd`:

```bash
sudo pacman -S qemu-desktop
sudo systemctl restart libvirtd
```

### Grant User Access (`libvirt` Group)

> **Gotcha:** Without membership in `libvirt`, `virt-manager` shows `No active connection to install on` and `virt-install` fails with `authentication unavailable: no polkit agent available` (unlike `virsh`, `virt-install` does not spawn a terminal Polkit prompt).

```bash
sudo usermod -aG libvirt "$USER"
```

Log out and back in for this to apply session-wide. To apply it immediately in your current terminal without logging out:

```bash
newgrp libvirt
```

### Ensure the `default` Storage Pool Exists

> **Gotcha:** Fresh libvirt installs have no `default` pool defined yet, causing `Storage pool not found: no storage pool with matching name 'default'`.

Check existing pools:

```bash
sudo virsh --connect qemu:///system pool-list --all
```

If `default` is missing, define, build, start, and autostart it:

```bash
sudo virsh --connect qemu:///system pool-define-as default dir --target /var/lib/libvirt/images
sudo virsh --connect qemu:///system pool-build default
sudo virsh --connect qemu:///system pool-start default
sudo virsh --connect qemu:///system pool-autostart default
```

### Ensure the `default` Virtual Network Is Active

> **Gotcha:** Fresh libvirt installs leave the `default` network stopped, causing `virt-install` to fail with `network 'default' is not active`.

```bash
sudo virsh --connect qemu:///system net-start default
sudo virsh --connect qemu:///system net-autostart default
```

---

## 2. Inspect & Stage the QCOW2 Image

Verify the image format, virtual size, and whether it relies on a backing file:

```bash
qemu-img info /path/to/<image>.qcow2
```

> **Gotcha (backing files):** If `qemu-img info` lists a `backing file`, the `.qcow2` is a thin overlay — place the backing file at the expected path or rebase it with `qemu-img rebase` before booting.

Copy the image into `/var/lib/libvirt/images/` and refresh the storage pool:

```bash
sudo cp /path/to/<image>.qcow2 /var/lib/libvirt/images/<image>.qcow2
sudo chmod 0644 /var/lib/libvirt/images/<image>.qcow2
sudo virsh --connect qemu:///system pool-refresh default
```

> **Gotchas:**
> - **`Permission denied`:** Keeping the `.qcow2` under `/home/$USER` (`0700`) blocks QEMU from traversing your home directory. Copying it to `/var/lib/libvirt/images/` avoids this (or grant search ACL: `setfacl -m u:libvirt-qemu:x ~`). If it still fails, check ownership of existing images (`ls -la /var/lib/libvirt/images/`) and match that user/group (commonly `root:root`, `libvirt-qemu:kvm`, or `qemu:qemu` depending on `/etc/libvirt/qemu.conf`).
> - **Image missing in `virt-manager`:** The storage pool cache is stale — re-run `sudo virsh --connect qemu:///system pool-refresh default`.

---

## 3. Option A: Import as the Boot Disk for a New VM

### CLI (Recommended)

```bash
sudo virt-install \
  --connect qemu:///system \
  --name <vm-name> \
  --memory 4096 \
  --vcpus 2 \
  --disk path=/var/lib/libvirt/images/<image>.qcow2,format=qcow2,bus=virtio \
  --import \
  --osinfo detect=on,require=off \
  --network network=default \
  --noautoconsole
```

> **Gotchas:**
> - **Windows images (`INACCESSIBLE_BOOT_DEVICE` BSOD):** Use `bus=sata` instead of `bus=virtio` unless VirtIO storage drivers are already installed inside the image, and set `--osinfo win10` (or `win11`, etc.) to enable Windows timers and Hyper-V enlightenments.
> - **`No bootable device` (BIOS vs. UEFI):** Add `--boot uefi` if the image uses a GPT/UEFI bootloader. To retry with different options, remove the VM definition first (this does not delete the `.qcow2` file): `sudo virsh --connect qemu:///system undefine <vm-name>`.
> - **`virt-viewer not installed` / hanging on `--wait -1`:** Keep `--noautoconsole` so `virt-install` returns immediately, then open the VM in `virt-manager`.

Open `virt-manager` (or run `newgrp libvirt` then `virt-manager` if you haven't re-logged in yet) and double-click the VM to view its console.

> **Gotcha:** If `QEMU/KVM` isn't listed or shows `Not Connected`, click **File → Add Connection...** → Hypervisor **QEMU/KVM** → **Connect**.

### GUI (`virt-manager`)

1. Ensure `QEMU/KVM` is connected (**File → Add Connection...** → **QEMU/KVM** → **Connect**).
2. Click **File → New Virtual Machine** → **Import existing disk image** → **Forward**.
3. Click **Browse...**, select `<image>.qcow2` from the `default` pool, and set the operating system.
4. Configure memory and CPU, then name the VM.
5. *(Optional)* Check **Customize configuration before install** to switch firmware (BIOS vs. UEFI/OVMF) or disk bus (`VirtIO` vs. `SATA` for Windows).
6. Click **Finish**.

---

## 4. Option B: Attach as an Additional Disk to an Existing VM

### CLI (Recommended)

List VMs and current block devices to pick an unused target name (e.g., `vdb`, `vdc`):

```bash
sudo virsh --connect qemu:///system list --all
sudo virsh --connect qemu:///system domblklist <vm-name>
```

Attach the `.qcow2` image (`--persistent` updates the VM definition; add `--live` if the VM is currently running and hotplug is supported; use `--targetbus sata` if the guest lacks VirtIO drivers):

```bash
sudo virsh --connect qemu:///system attach-disk <vm-name> \
  /var/lib/libvirt/images/<image>.qcow2 \
  vdb \
  --driver qemu \
  --subdriver qcow2 \
  --targetbus virtio \
  --persistent
```

Verify the attached disks:

```bash
sudo virsh --connect qemu:///system domblklist <vm-name>
```

To detach it later:

```bash
sudo virsh --connect qemu:///system detach-disk <vm-name> vdb --persistent
```

### GUI (`virt-manager`)

1. Open the VM window and click the **Show virtual hardware details** (lightbulb) icon.
2. Click **Add Hardware** → **Storage**.
3. Select **Select or create custom storage** → **Manage...** → pick `<image>.qcow2` from the `default` pool.
4. Set **Device type** to `Disk device` and **Bus type** to `VirtIO` (use `SATA` if the guest OS lacks VirtIO drivers).
5. Click **Finish**.
