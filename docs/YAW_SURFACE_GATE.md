# Yaw / surface / tired gate (permanent, Dec 18, 2026)

1. Yaw direction NEVER chosen/labelled/random: sign(delta_phi) =
   -sign((r x J)_y) from actual contact point r and impulse J.
   Wrong-sign yaw = FAIL, not shown. (Rocket Kick Dec 18 root cause.)
2. Spin trigger: |omega_phi| >= 0.35 rad/s AND predicted |theta| >= 15
   deg, else settle only. No-trigger cases must show yaw ~0.
3. Magnitude: measured physics-added yaw within 6 deg of prediction
   theta = omega*t_air + omega^2/(2 alpha), alpha from landing surface.
4. 360-class supine spin only with extreme labelled inputs (velocity,
   mass, coupling, offset) crossing threshold by computation.
5. Surface: friction/slide/spin/sound from landing surface table;
   impact sound triggered by contact impulse, surface switch + RTPC
   intensity; footsteps by foot plant. Estimates labelled, never
   presented as 2K file values.
6. Tired: SOURCE branch vs CREATED-VARIANT labelled every beat;
   orientation-locked aftermath, default no rotation on back.
7. Velocity variants: J scales with entry velocity, source core intact.
