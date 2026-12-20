---
uid: a7bc158c-76e3-411f-9e42-4a6dd33bd85a
title: 2026-12-18-gaming-drive-nvme-migration
kind: ""
source: ""
date: ""
tags: []
people: []
related: []
---
# Gaming Drive Hardware Switch (1TB SATA SSD -> 2TB NVMe)

**Date:** 2026-12-18

## Summary

Replaced the retiring 1TB Samsung SATA SSD (`gaming`) with a new 2TB WD Blue M.2 NVMe drive at `/mnt/gaming`, starting fresh (Steam games only; no data migration needed) and switching `/etc/fstab` and Ansible config from `UUID` to `LABEL=gaming`.

### Hardware Details

| Role | Device | Model | Partition / FS | Label | UUID |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Retired** | `/dev/sda` (USB/SATA) | Samsung SSD 860 EVO 1TB (`S5B3NR0NB31138H`) | Raw disk `ext4` (wiped) | `gaming` (cleared) | `71120adf-28c2-42b3-bd44-363eacda02af` |
| **New** | `/dev/nvme2n1p1` | WD Blue SN5100 2TB (`25474X801828`) | GPT + 1 partition, `ext4` (`-m 0`) | `gaming` | `510b9fcf-d6ab-46a7-920f-77faf8322db5` |

## Steps Taken

### 1. Partition and Format New NVMe Drive
Created a GPT partition table with a single aligned partition (`/dev/nvme2n1p1`) and formatted it as `ext4` with label `gaming` and `0%` root-reserved blocks (`-m 0`, reclaiming ~93 GB on a non-OS drive):

```bash
sudo parted -s /dev/nvme2n1 mklabel gpt mkpart primary ext4 0% 100% && \
sudo udevadm settle && \
sudo mkfs.ext4 -L gaming -m 0 /dev/nvme2n1p1
```

### 2. Unmount Old Gaming SSD
Because the active shell and CLI session had their working directory inside `/mnt/gaming`, used a lazy unmount (`-l`) to detach `/dev/sda` immediately:

```bash
cd ~ && sudo umount -l /mnt/gaming
```

### 3. Update `/etc/fstab`, Mount New Drive, and Restore Ownership
Updated `/etc/fstab` to mount by `LABEL=gaming`, reloaded systemd's fstab generator, mounted `/dev/nvme2n1p1` explicitly (avoiding label collision before `/dev/sda` was wiped), and restored `tylerkilburn:tylerkilburn` ownership:

```bash
sudo sed -i 's|^UUID=71120adf-28c2-42b3-bd44-363eacda02af /mnt/gaming |LABEL=gaming /mnt/gaming |' /etc/fstab && \
sudo systemctl daemon-reload && \
sudo mount -o defaults,noatime /dev/nvme2n1p1 /mnt/gaming && \
sudo chown tylerkilburn:tylerkilburn /mnt/gaming && \
findmnt /mnt/gaming && df -h /mnt/gaming
```

Resulting `/etc/fstab` entry:
```text
LABEL=gaming /mnt/gaming ext4 defaults,noatime 0 0
```

Verified `1.8T` available on `/dev/nvme2n1p1` mounted at `/mnt/gaming` (`rw,noatime,stripe=8`).

### 4. Update Ansible Playbook in `.dotfiles`
Updated `~/.dotfiles/ansible/playbooks/arch/gaming.yaml` (`Mount gaming drive on boot` task):
- Changed `src: UUID=71120adf-28c2-42b3-bd44-363eacda02af` to `src: LABEL=gaming`.

Committed the change:
```bash
git -C ~/.dotfiles add ansible/playbooks/arch/gaming.yaml && \
git -C ~/.dotfiles commit -m "chore(ansible): mount gaming drive by label instead of UUID"
```

### 5. Wipe Old SSD Signatures and Label
After restarting the CLI session to release the kernel's lazy-unmount hold on `/dev/sda`, wiped its filesystem signatures and old `gaming` label so there would be no duplicate `LABEL=gaming` on boot:

```bash
lsblk -o NAME,SIZE,TRAN,MODEL,FSTYPE,LABEL,MOUNTPOINT /dev/sda && \
sudo wipefs -a /dev/sda && \
sudo udevadm settle && \
lsblk -o NAME,SIZE,FSTYPE,LABEL,MOUNTPOINT /dev/sda /dev/nvme2n1 && \
sudo findmnt --verify
```

### 6. Verify Boot Readiness
- Checked `/etc/fstab`, `/proc/mounts`, `/proc/cmdline`, `/etc/default/grub`, `/etc/mkinitcpio.conf`, and `/run/systemd/generator/mnt-gaming.mount` — confirmed no remaining references to `/dev/sda` or the old UUID, and root/boot/data mounts untouched.
- Ran an end-to-end boot-mount test to confirm udev's `by-label/gaming` symlink resolves to `/dev/nvme2n1p1` and `mount -a` mounts it cleanly:

```bash
readlink -f /dev/disk/by-label/gaming && \
sudo umount /mnt/gaming && \
sudo mount -a && \
findmnt /mnt/gaming
```

### 7. Power Down Old Drive
Confirmed `/dev/sda` had no active mounts in `/proc/mounts` and powered it down cleanly:

```bash
udisksctl power-off -b /dev/sda
```

## Follow-Up Notes
- Re-add `/mnt/gaming` as a Steam Library folder in Steam.
- `~/.dotfiles/linker/linker.yaml` references HOTAS config paths under `/mnt/gaming/SteamLibrary/steamapps/compatdata/` (MW5 Clans / MW5 Mercs); these will align again once those games are reinstalled.
