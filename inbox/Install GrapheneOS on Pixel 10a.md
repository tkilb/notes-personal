---
uid: 4a8d2c19-7e3b-4c51-9a14-82e7b903f1d2
title: Install GrapheneOS on Pixel 10a
kind: runbook
source: https://grapheneos.org/install/cli
date: 2026-11-28
tags: [runbook, grapheneos, pixel-10a, stallion, arch-linux, fastboot, android]
people: []
id: install-grapheneos-pixel-10a
aliases: []
related: []
---

# Facts and Requirements

- **Target Host OS**: Arch Linux (bare metal; avoid VMs due to unreliable USB passthrough)
- **Target Device**: Google Pixel 10a (codename: `stallion`)
- **Verified Boot Key Hash (Pixel 10a)**: `d8f879d10419eddc9fcda6280718be763f6bf12299e1f72df3ea8ad8a8eb7f80`
- **Host Requirements**:
  - Up-to-date Arch Linux system (`sudo pacman -Syu`)
  - At least 2 GB of free memory and 32 GB of free storage space
  - Single persistent terminal session for the entire installation
- **Hardware Requirements**:
  - Carrier-agnostic (unlocked) Pixel 10a (ideally updated to latest stock firmware first)
  - High-quality standards-compliant USB-C cable (use the packaged cable if possible)
  - Direct connection to a motherboard/laptop USB port (do **not** use a USB hub or desktop front-panel ports)
- **Destructive Operation**: Unlocking and locking the bootloader will completely wipe all user data on the device.

---

# Instructions

## Step 1: Enable OEM Unlocking on the Pixel 10a

1. Boot the Pixel 10a into the stock OS and connect to Wi-Fi / internet (required for the stock OS to verify the SKU is not carrier-locked).
2. Enable Developer Options:
   - Go to **Settings > About phone**
   - Repeatedly tap **Build number** until a toast confirms Developer mode is enabled.
3. Enable OEM Unlocking:
   - Go to **Settings > System > Developer options**
   - Toggle on **OEM unlocking**.

---

## Step 2: Prepare Arch Linux Host & Install Dependencies

Use a single terminal session for the remaining steps.

1. Install `fastboot` (`android-tools`), Android udev rules for non-root USB flashing (`android-udev`), `openssh` (for signature verification), and `libarchive` (provides `bsdtar`):

   ```bash
   sudo pacman -S --needed android-tools android-udev openssh libarchive
   ```

2. Verify `fastboot` version is at least `35.0.1`:

   ```bash
   fastboot --version
   ```

3. Stop `fwupd.service` if installed/running to prevent it from claiming the device's fastboot USB interface (`fwupd` is not installed by default on Arch Linux; if you see `Unit fwupd.service not loaded`, you can safely ignore it and proceed):

   ```bash
   systemctl is-active --quiet fwupd.service && sudo systemctl stop fwupd.service
   ```

---

## Step 3: Boot Device into Fastboot Mode & Connect

1. Reboot or power off the Pixel 10a, then hold the **Volume Down** button while booting until the screen displays a red warning triangle and **Fastboot Mode**.
   - > [!IMPORTANT]
     > Do **not** press the Power button on the "Start" menu item. The device must remain paused in the Fastboot Mode menu.
2. Connect the Pixel 10a directly to your Arch Linux machine via USB.
   - *(Note: If the phone was already plugged in before installing `android-udev`, unplug and reconnect it now so the udev rules apply.)*
3. Confirm the host detects the device:

   ```bash
   fastboot devices
   ```

---

## Step 4: Unlock the Bootloader

> [!CAUTION]
> Unlocking the bootloader wipes all data on the device.

1. Run the unlock command:

   ```bash
   fastboot flashing unlock
   ```

2. **Confirm on the Pixel 10a screen**:
   - Running `fastboot flashing unlock` replaces the phone's Fastboot screen with a warning screen asking **"Unlock bootloader?"**.
   - Look at the top-right edge of the phone screen (next to the physical buttons): by default it says **"Do not unlock the bootloader"**.
   - Press **Volume Up** (or **Volume Down**) once so the label changes to **"Unlock the bootloader"**.
   - Press the **Power** button once to confirm.
   - The phone will wipe its data and return to the **Fastboot Mode** screen, where the bottom text will now read `Device state: unlocked` in red.

---

## Step 5: Download and Verify GrapheneOS Factory Images

The Pixel 10a device codename is `stallion`.

1. Create a working directory with at least 32 GB of free space (avoid `/tmp` as it is backed by `tmpfs` RAM/swap on Arch Linux):

   ```bash
   mkdir -p ~/Staging/grapheneos && cd ~/Staging/grapheneos
   ```

2. Set the target release version (check <https://grapheneos.org/releases#stallion> for the latest Stable version; as of 2026-11-28, Stable is `2026111800`):

   ```bash
   export DEVICE_NAME="stallion"
   export VERSION="2026111800"
   ```

3. Download the official GrapheneOS factory images public signing key (`allowed_signers`):

   ```bash
   curl -O https://releases.grapheneos.org/allowed_signers
   ```

   Verify that `cat allowed_signers` matches:

   ```text
   contact@grapheneos.org ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIIUg/m5CoP83b0rfSCzYSVA4cw4ir49io5GPoxbgxdJE
   ```

4. Download the Pixel 10a factory install zip and its signature:

   ```bash
   curl -O "https://releases.grapheneos.org/${DEVICE_NAME}-install-${VERSION}.zip"
   curl -O "https://releases.grapheneos.org/${DEVICE_NAME}-install-${VERSION}.zip.sig"
   ```

5. Verify the archive signature using `ssh-keygen`:

   ```bash
   ssh-keygen -Y verify -f allowed_signers -I contact@grapheneos.org -n "factory images" \
     -s "${DEVICE_NAME}-install-${VERSION}.zip.sig" < "${DEVICE_NAME}-install-${VERSION}.zip"
   ```

   Expected output:

   ```text
   Good "factory images" signature for contact@grapheneos.org with ED25519 key SHA256:AhgHif0mei+9aNyKLfMZBh2yptHdw/aN7Tlh/j2eFwM
   ```

---

## Step 6: Extract and Flash Factory Images

1. Extract the verified factory images archive with `bsdtar`:

   ```bash
   bsdtar xvf "${DEVICE_NAME}-install-${VERSION}.zip"
   cd "${DEVICE_NAME}-install-${VERSION}"
   ```

2. Run `flash-all.sh`:
   - > [!TIP]
     > Arch Linux mounts `/tmp` as `tmpfs` (50% of RAM by default), which often runs out of space during flashing. Passing a local disk-backed `TMPDIR` avoids `No space left on device` errors during flashing.

   ```bash
   mkdir -p tmp && TMPDIR="$PWD/tmp" bash flash-all.sh
   ```

3. Wait for the script to finish completely.
   - The device will automatically flash firmware, reboot into fastboot, and flash the OS partitions.
   - **Do not touch or unplug the device** until the terminal prompt returns and the device rests at the bootloader interface.

---

## Step 7: Lock the Bootloader

> [!IMPORTANT]
> Locking the bootloader is mandatory to enable full Verified Boot and wipes user data one final time. Lock it immediately before setting up the OS.

1. While the device is at the bootloader interface, execute:

   ```bash
   fastboot flashing lock
   ```

2. **Confirm on the Pixel 10a screen**:
   - Look at the Pixel screen—it will now show a confirmation screen asking **"Lock bootloader?"**.
   - Look at the top-right edge next to the physical buttons: by default it says **"Do not lock the bootloader"**.
   - Press **Volume Up** (or **Volume Down**) once so the label changes to **"Lock the bootloader"**.
   - Press the **Power** button once to confirm.
   - The phone will wipe data again and return to the Fastboot Mode screen with `Device state: locked`.

---

## Step 8: Post-Installation & Verification

### 8.1 Boot and Verify Key Hash

1. Look at the **Fastboot Mode** screen on the phone: the top-right label next to the Power button should say **Start** (if not, press the Volume buttons until **Start** is shown).
2. Press the **Power** button once to exit Fastboot Mode and boot the phone.
3. A few seconds into booting (before the Google/GrapheneOS boot animation), a black screen with a **yellow warning triangle** will briefly appear saying **"The boot loader is locked and software integrity is verified. Your device is loading a different operating system"** along with an **`ID:`** hash (you can press **Power** to pause the countdown on this screen if you want more time to read it).
4. Confirm that `ID:` hash matches the official **Pixel 10a** Verified Boot key hash:

   ```text
   d8f879d10419eddc9fcda6280718be763f6bf12299e1f72df3ea8ad8a8eb7f80
   ```

### 8.2 Disable OEM Unlocking

1. Complete the initial GrapheneOS setup wizard.
2. On the final setup screen, ensure the **Disable OEM unlocking** toggle remains checked (enabled by default).

### 8.3 Hardware-Based Attestation (Optional)

- Use the pre-installed **Auditor** app on the Pixel 10a paired with a second Android device running Auditor (or the `<https://attestation.app>` monitoring service) to cryptographically verify hardware, firmware, and OS integrity via QR code.

---

# Troubleshooting & Common Pitfalls

### 1. `fastboot` hangs on `< waiting for any device >` or Permission Denied
- **Cause**: Missing `android-udev` rules or cable was plugged in before rules were installed.
- **Remedy**: Ensure `android-udev` is installed, unplug the USB cable, verify the phone is on the **Fastboot Mode** screen (red triangle), and plug it into a direct motherboard/laptop port.

### 2. Device Claimed / Busy USB Interface Error
- **Cause**: `fwupd` is intercepting the fastboot connection.
- **Remedy**: Run `sudo systemctl stop fwupd.service` and reconnect the device.

### 3. Flashing Fails with `No space left on device`
- **Cause**: `/tmp` (`tmpfs`) ran out of RAM during payload extraction.
- **Remedy**: Run the flash script with a disk-backed temporary directory:
  ```bash
  mkdir -p tmp && TMPDIR="$PWD/tmp" bash flash-all.sh
  ```

### 4. Reverting Back to Stock Google OS (Reference)
If you ever need to return the Pixel 10a to stock Android:
1. Enable OEM unlocking, boot into Fastboot Mode, and run `fastboot flashing unlock`.
2. Erase the custom GrapheneOS verified boot key before flashing stock images:
   ```bash
   fastboot erase avb_custom_key
   ```
3. Flash the official Google stock factory images and re-lock the bootloader (`fastboot flashing lock`).
