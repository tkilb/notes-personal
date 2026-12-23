# 02 No head tracking in game

Work top to bottom; stop when fixed.

1. Reload the mission (quit to menu, load again). The game inits TrackIR only at mission load.
2. Is the daemon alive and did it see the game?
   ```
   systemctl --user status opentrack-nuclear
   grep -v ERROR ~/.cache/opentrack-nuclear.log | tail
   ```
   Missing `starting tracker` / `starting bridge` lines = see step 5.
3. Tracker on?
   ```
   busctl --user get-property com.github.opentrack /com/github/opentrack com.github.opentrack IsTrackerRunning
   ```
   `b false` -> start it: `busctl --user call com.github.opentrack /com/github/opentrack com.github.opentrack StartTracker`, then reload the mission.
   "name is not activatable" -> opentrack isn't running (someone closed it). Wait for the daemon, or restart it: `systemctl --user restart opentrack-nuclear`, then start the game fresh.
4. Bridge up?
   ```
   pgrep -af opentrack-bridge.opentrack-wrapper
   ```
   Empty while the game runs: `~/bin/opentrack-nuclear bridge` (game must be running). The daemon normally restarts it within ~2 s.
5. Daemon never reacted: restart it and the game.
   ```
   systemctl --user restart opentrack-nuclear
   ```
   Then close and relaunch Nuclear Option.
6. Registry pointer sanity: `~/bin/opentrack-nuclear status` (game's NPClient location must point into `~/opentrack-bridge/`; the game container only sees `$HOME`).
7. Camera sees LEDs? See 04 and 07.

Do NOT click Stop/Start in the opentrack UI mid-game as a fix. It kills the bridge; if you must, restart the bridge and reload the mission.
