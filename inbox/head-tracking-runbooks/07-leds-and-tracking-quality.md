# 07 LEDs and tracking quality

Symptoms and fixes
- Loses LEDs around 60 deg yaw: the LEDs are directional (blob size varied 11-14x with angle). Use wide-angle (120-140 deg) IR LEDs or put a diffuser (frosted tape) on each.
- Looking up loses tracking: the cap LEDs tilt away. Raise the camera so it looks down at the cap, or tilt it slightly up at your face.
- Jumpy every few seconds: confirm MJPEG on, 120 fps, fixed exposure (see 04), lights off.
- Octopus-like camera drift in pose/pitch: re-run Start calibration with the cap on and in its normal position.
- Different brightness per LED: replace the weak one. After replacing the right LED all three had peak 254, areas ~166-259 at cutoff 180, triangle ~100 px wide.

Layout notes
- Keep non-coplanar points (Cap model uses depth) to avoid pose flipping; a flat triangle is usually worse.
- Wider spacing -> steadier angles.
- A faint 4th dot (area ~26, peak 133) at a low cutoff was a reflection and is below threshold; no action needed.

Quick frame check: with opentrack's video widget (UI, daemon stopped) you should see exactly 3 white blobs on black; a 4th or a missing blob is the problem.
