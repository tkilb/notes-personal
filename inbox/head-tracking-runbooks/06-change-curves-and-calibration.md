# 06 Change curves and calibration

Always: stop the daemon, close opentrack, back up, edit, restart.
```
systemctl --user stop opentrack-nuclear; pkill -TERM -x opentrack
cp ~/.config/opentrack-2.3/default.ini ~/.config/opentrack-2.3/default.ini.bak-$(date +%H%M%S)
```

Easiest path: open `opentrack` (UI), Mapping tab, drag curves, Save. Do it with the daemon stopped.

Current curves (head angle -> view angle), set via the ini
- Yaw: (15,15) (30,45) (45,100) (60,180). Head limit ~60 deg (LEDs lost beyond).
- Pitch: (10,12) (20,32) (30,60) (45,90). Symmetric: up and down share one curve.
- Roll: flat at 0 (disabled). If the game still rolls, check the game's own TrackIR roll setting.

Curves are mirrored, can't differ for up vs down and can't have an offset at center.

ini format: `[spline-yaw]`, `[spline-pitch]`, `[spline-roll]` hold `points=@Variant(...QList<QPointF>...)`: big-endian doubles x,y per point. Hand editing is error prone; prefer the UI or a script.

Restore a backup
```
cp ~/.config/opentrack-2.3/default.ini.bak-XXXXXX ~/.config/opentrack-2.3/default.ini
```

Calibration facts (PointTracker, Cap model)
- Model dims came from caliper measurements (one correction: 60 mm, not 65 mm).
- Model position panel has a "Start calibration" step. Don't skip it after changing LEDs.
- Saved: `cap-y=60`, `cap-z=100` (positive). Others default (cap-x 40).
- Camera FOV 90, 1280x800 @120.
- After replacing an LED, re-run Start calibration and re-center.
