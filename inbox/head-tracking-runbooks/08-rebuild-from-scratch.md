# 08 Rebuild from scratch

1. Install opentrack (AUR, tested 2026.1.0) and `v4l-utils`.
2. Plug the camera; confirm `/dev/video0` (see 04).
3. Bridge: DLLs and `proton.env` live in `~/opentrack-bridge/` (must be under `$HOME`; the game container sees only `$HOME`). `proton.env` holds the saved Proton environment used with plain wine. `~/bin/opentrack-nuclear register` writes the registry key `HKCU\Software\NaturalPoint\NaturalPoint\NPClient Location` in the game prefix `/mnt/gaming/SteamLibrary/steamapps/compatdata/2168680/pfx`.
4. opentrack settings: Input PointTracker 1.1 (Cap), 1280x800 @120, MJPEG on; Output Wine ("Wine" radio, custom wine path `~/.local/share/Steam/compatibilitytools.d/Proton-CachyOS Latest/files/bin/wine`, prefix = game prefix, protocol Both); Filter AccelaHamilton. The Proton/Steam Play radio does not work with Proton-CachyOS.
5. Calibrate: measure LEDs, enter in Model position, Start calibration.
6. F12 center: Hyprland bind `F12` -> `~/bin/ot-center` (D-Bus Center). opentrack's own global shortcut doesn't work on Wayland.
7. Service: `systemctl --user enable --now opentrack-nuclear`.
8. CPit: pinkie push `orion2.p2` -> `key:KEY_F12` in `nuclear-option.yaml`.
9. Test: launch the game, load a mission, check 01 health check.

Don't create `~/.wine` (opentrack made an empty one by mistake once); don't symlink the compatdata folder into the Steam dir.
