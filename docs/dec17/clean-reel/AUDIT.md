# Many-animations reel audit (Dec 17)

Owner verdict correct: not landing cleanly like Spear 4 / Clothesline 14.

## Measured causes (24-move reel)
- 8/24 were SINGLE-actor guides presented under a "paired, both bodies" HUD: Shotgun Dropkick 5, Flashing Elbow 1, Kneeling Armbar Takedown, Butterfly Lock 1, Punch reversal - Hogan, Slingshot Single Leg Dropkick, IYO SKY Rope Climb 2, Front Slam 2. Only one body rendered.
- 10/24 were centre-cropped to 4.2s (dur>4.2 rule), cutting setup and/or landing: Scoop Slam 7, Exploder, Gorilla Press, Blue Thunder, Axe Kick, Shotgun, Triple Clotheslines, Armbar, Butterfly, Front Slam.
- Selection picked candidate closest to 3.0s duration, ignoring segment/branch/role: several picks start mid-move or already down (e.g. Tombstone aY0.42/dY0.68, Dudebuster 0.44/0.32, Faithbreaker 0.40/0.07, Powerbomb 0.67/0.36), some role-swapped vs label.
- Joint-speed spikes >20 m/s in 11/24 (segment splices): Exploder 26.8, Gorilla 27.9, Blue Thunder 22.7, Faithbreaker 28.7, Axe 22.9, Kinshasa 27.3, Triple 24.1, Powerbomb 29.3, Butterfly 29.2, Front Slam 26.1, Flashing 22.8.
- Floor penetration: RKO minY -0.52, Big Boot -0.20.
- New positional depenetration (pen*0.45 per segment pair, up to 144 pairs/frame, offset cap 26cm) fought the guide in holds — the spear/clothesline clean reel did not have it. This shoved joints off-guide at contact.
- Pass by clean standard (true pair, full segment, standing start, defender-down end, no spike, no floor pen): only ~5/24 (Rocket Kick 1, Fallaway, Samoan Spike alt, Scoop Slam uncropped, Triple uncropped long). 19/24 fail at least one gate.

## Generic fix (pipeline, not per-move tuning)
Gate every guide before showing: true paired (d every frame); start both pelvisY>=0.80; end defender pelvisY<=0.40, attacker>=0.65; duration 2.0-5.5s full segment, never centre-crop; max joint speed <=16 m/s; minY>=-0.12; closest joint contact <=0.18m. 70 named moves pass in current 2,480 registry.
Renderer: positional depenetration removed (impulse only), physics offset cap 26cm -> 8cm, stiff guide authority both bodies, neutral carry (momentum factor 1.0).

## Corrected reel
10 moves, all gate-pass: Hip Toss 1, Scoop Slam 7, Rocket Kick 1, Clothesline 18, Samoan Spike 1, Spinebuster 15, Snapmare & Big Boot, Running Lariat, 619, Hogan Leg Drop - reversal.
