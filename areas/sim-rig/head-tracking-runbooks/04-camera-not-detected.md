# 04 Camera not detected / bad image

```
ls -l /dev/video*
v4l2-ctl --list-devices
lsusb | grep -i -E 'arducam|ov9281'
```
Missing device: the fix last time was a bad cable and then a good port. Try another cable, a direct port on the PC (not a monitor hub), and check `dmesg | tail`.

Exposure resets on every replug or reboot. Re-apply (the `run` subcommand does this too):
```
v4l2-ctl -d /dev/video0 -c auto_exposure=1 -c exposure_time_absolute=8 -c gain=0 -c backlight_compensation=0
```
If the picture is dark or too white: exposure up (e.g. 15) or down; gain 0 stays. Only the 3 LEDs should be bright, everything else black.

120 fps works only in MJPG. In opentrack: 1280x800, 120 fps, and "MJPEG compression" checked (`use-mjpeg=true`). Without it you get low fps and jumpy tracking.

Ambient light: lights off or no sunlit windows helps; a bright monitor in view can add false blobs.
