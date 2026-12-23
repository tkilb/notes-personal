# 01 Daily use

Goal: play with head tracking with no manual steps.

1. Launch Nuclear Option from Steam. The `opentrack-nuclear` user service notices the game, waits ~12 s, starts opentrack headless, turns tracking on and starts the bridge.
2. Wait for the main menu, then load a mission.
3. Center: F12 or the Orion2 pinkie push button (`orion2.p2`). Do it sitting normally.
4. Quit the game normally. The service stops tracking, kills the bridge and quits opentrack.

Tips
- To sit "higher": lower your head a bit, press center, then sit up.
- Steam's screenshot key is also F12; change it in Steam > Settings > In Game if screenshots pop up.
- Don't open or close the opentrack UI during play. Stopping tracking kills the game's link until the next mission load.

Quick health check
```
systemctl --user status opentrack-nuclear
tail -20 ~/.cache/opentrack-nuclear.log | grep -v ERROR
```
Healthy session in the log: `game process found` -> `starting tracker` -> `starting bridge` -> later `game gone` -> `quitting opentrack`.
