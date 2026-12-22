# Head tracking runbooks (opentrack + Nuclear Option, Linux)

Setup: Arducam OV9281 IR camera (`/dev/video0`) + 3-LED IR cap, opentrack (PointTracker, Cap model) -> Wine/TrackIR bridge -> Nuclear Option (Steam 2168680, Proton-CachyOS Latest).

| # | Runbook | Use when |
|---|---|---|
| 01 | daily-use | Normal play |
| 02 | no-head-tracking-in-game | View is dead or stuck |
| 03 | service-and-daemon | Start/stop/inspect the background watcher |
| 04 | camera-not-detected | `/dev/video0` missing, dark or wrong image |
| 05 | game-wont-launch-or-wont-close | Steam stuck on "running", Proton hangs |
| 06 | change-curves-and-calibration | Tweak feel, restore backups |
| 07 | leds-and-tracking-quality | Lost LEDs, jitter, limited turn range |
| 08 | rebuild-from-scratch | New machine or broken install |

Key files
- `~/bin/opentrack-nuclear` (subcommands: run, bridge, auto, daemon, status, register)
- `~/.config/systemd/user/opentrack-nuclear.service`
- `~/.config/opentrack-2.3/default.ini` (+ `default.ini.bak-*` backups)
- `~/opentrack-bridge/` (bridge DLLs, `proton.env`)
- `~/.cache/opentrack-nuclear.log`
- `~/.gamefiles/cpit/profiles/nuclear-option.yaml` (pinkie push `orion2.p2` -> F12 center)
- `~/.dotfiles/hypr/hyprland.lua` (F12 -> `~/bin/ot-center`; uncommitted at time of writing)

Hard rules
1. opentrack tracking must be STOPPED while the game launches (a live tracker/bridge holds the Wine prefix and blocks Proton).
2. The game only connects to the tracker when a mission loads. Tracking started later needs a mission reload.
3. Every opentrack Stop/Start kills the bridge; it must be restarted.
4. Never `proton run` the bridge (rewrites the prefix, froze the game).
5. Don't edit `default.ini` while opentrack is open: it rewrites the file on exit.
