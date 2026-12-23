# 05 Game won't launch / Steam stuck on "running"

Cause: a Wine process (bridge or tracker) holds the game prefix.

Won't launch: something started before the game.
```
systemctl --user stop opentrack-nuclear
busctl --user call com.github.opentrack /com/github/opentrack com.github.opentrack StopTracker
pkill -f opentrack-bridge.opentrack-wrapper
pkill -x opentrack
```
Wait ~10 s, launch from Steam, then `systemctl --user start opentrack-nuclear`.

Steam still shows running after quitting:
```
pgrep -af 'wineserver|NuclearOption|opentrack'
pkill -f opentrack-bridge.opentrack-wrapper   # then wait a few seconds
```
Wineserver should exit within seconds. Leftover `steam-runtime-launch-client/supervisor` processes can sit around a bit; if still stuck after a minute, `pkill wineserver` then restart Steam.

Never use `proton run` for the bridge. Never launch the game with opentrack tracking active.
