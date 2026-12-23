# 03 Service and daemon

The daemon is a systemd user unit running `~/bin/opentrack-nuclear daemon`. It idles, then per game session runs `auto`, which handles opentrack, tracker, bridge and cleanup.

```
systemctl --user status opentrack-nuclear      # state
systemctl --user restart opentrack-nuclear     # after editing the script
systemctl --user disable --now opentrack-nuclear   # turn it off for good
systemctl --user enable --now opentrack-nuclear    # turn it back on
journalctl --user -u opentrack-nuclear -n 50   # service output
tail -f ~/.cache/opentrack-nuclear.log         # session events
```

Manual single session (no daemon): `~/bin/opentrack-nuclear auto` before or during game launch.

Run opentrack with its UI (calibration, curves): stop the daemon first so it doesn't fight you, then run `opentrack` from a terminal (or `~/bin/opentrack-nuclear run`, which also sets camera exposure).
```
systemctl --user stop opentrack-nuclear
~/bin/opentrack-nuclear run
# ...when done, close opentrack, then:
systemctl --user start opentrack-nuclear
```
The daemon runs opentrack with `QT_QPA_PLATFORM=offscreen` (no window).

Known limitation: the supervisor starts tracking once per session. If tracking is stopped mid-game it won't turn it back on.
