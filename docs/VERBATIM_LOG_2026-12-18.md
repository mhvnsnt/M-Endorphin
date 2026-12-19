# Verbatim log — 2026-12-18

## Owner order, Dec 18 10:48 CST

"Alright how can we get more of the animations working all of them working exactly perfectly like they do from the source and then so we can start building the variations also like you know go pull in like the pedigree the sweet chain music. There's a bunch of find all the grapple and strike animations that have a tired animation attached to them for when you're low stamina or hurt where you do a tired reaction and you stay down with your opponent when after you do the move because that's something that you're missing and that's something that we're going to upgrade on and improve on especially like also the different reversal states. reversing with different moves and blending any move reverse into any other move just like how MDK does it."

## Owner verdict + orders, Dec 18 17:34 CST (relayed summary, not word-for-word)

Verdict: tired Sweet Chin Music placement correct; Pedigrees correct.
Orders: build the variant system; fix the SCM pin orbit.

## Owner addendum, Dec 18 17:35 CST (relayed summary, not word-for-word)

Purpose of perfecting animations/skeleton/rig in M-Endorphin (no Bannon
models here) is to take the fixed clean-from-source animations over to the
Bannon repo/game and fix its targeting/weighting/rig. Include an
export/integration pack for Bannon in the landing
(docs/BANNON_EXPORT_PACK.md).

## Owner corrected cross-repo rule, Dec 18 17:39 CST (relayed summary)

M-Endorphin perfects animations/skeleton/rig so everything that moves /
fixes / corrects animations crosses over and stacks onto Bannon models.
Bannon characters/models do NOT go into M-Endorphin; M-Endorphin
procedural models/ring do NOT go to Bannon. Everything from M-Endorphin
that fixes animations crosses — whatever is missing/broken, all
animations, cleaner source mapping/mechanics. Both crews share the same
animation bank; exact bank difference with counts in
docs/BANNON_EXPORT_PACK.md.

## Dec 18, 2026 20:48 CST — German Suplex tired orientation + spin (owner)
Okay I like the tired variant of the German suplex but you gotta pull in how
WWE 2K does their rotation and orientation and stuff from their sources
because you kind of rotated when he got tired you kind of rotated him a
little bit while he was on his back when he should have kind of stayed
perpendicular. It's some moves where yeah the force and velocity of what
they were doing might spin them or turn them. Like it's some possibility
somebody might German suplex somebody so hard they hit a 45 degree 90 degree
180 or even 360 or more degree spin once they land on their back on the
ground after releasing but in that moment he didn't look like he had enough
torque to do that but you can code in all that stuff where it's possible and
where it actually looks realistic. And has that variant and dynamic stuff.
But in that one you need to show it to me again where he doesn't rotate once
he hits his back. But then show me ones where it has real code and industry
standard and retail game code of how their moves and IK and positioning
work. That shows him doing a version a variation of it with enough force
that gives him all those different degrees of spinning on different
animations like show me each one like That I named and name how many degrees
you rotated him right there and make one that gives him reason to rotate
that much and show it to me but at default he shouldn't be rotating.

## Dec 18, 2026 21:10-21:18 CST — yaw direction, surfaces, tired/velocity (owner, substance)
Rocket Kick spin yawed wrong direction: foot/angle he hit with should yaw
other way. Pull top industry/retail physics giving real reasons to yaw in
right direction: force, velocity, torque, speed, impact. 360 after German
suplex needs extreme velocity/torque; no reason = random = glitch not
feature. Same all yaw/rotation. Pull all surfaces/friction points from
2K26 files: mat, apron, floor, concrete, post metal, ropes, steps, table;
friction, zoning, impact sounds + timing, footstep sounds. Strikes/grapples/
dives/submissions all tired variations, deliveries, impacts, velocity
versions; moves that could be tired get tired, already-tired get diversity.
Rocket Kick tired really cool; dropkicks lay out instead of get up — pull
more source tired, show different moves, confirm ways 2K does tired.

## Dec 18 21:47-21:49 CST owner (substance)
Good. Compute yaw direction generally: Rocket Kick sometimes other direction by foot hit;
kicks/dropkicks/midair/coming down/sliding variances; opponent yaw may/may not follow thrower
by angle/velocity; directional throw inputs; pull 2K26 code improve. Ring/rope/mat/apron/
turnbuckle+pad physics in animation, climbing turnbuckles/middle rope, triggers/buttons/inputs.
Vision: modding 2K26 quality, visual stripped Endorphin shell procedural models, improve
muscles/bones, organs, GTA6 dismemberment extremes, wrestling to extremes.
Correction: tired only trigger when you DON'T pin unless tired pin attached; Slapjack + next
look normal move + normal pin not tired. Slapjack standing strike wrong, standing front grapple;
label every move how it comes from 2K26 files, no guessing, gate+standard no regress.

## Dec 18, 2026 22:56 CST — midair yaw + Dropkick 11 setup (owner, substance verbatim)
Yaw must be calculated/computed during impact, off impact, and midair,
not just off landing/hitting the ground; sometimes landing-only makes
sense, not always. Research all the physics, top industry standard,
wire on top of WWE 2K26. Dropkick 11 example: positioning/world space
off from source, opponent positioned and contact wrong, animation not
landing correctly. Fix any animations where that is happening; can't
build on broken animations. Some don't need changing; audit which are
and which aren't having that issue like Dropkick 11.

## Dec 18, 2026 23:58 CST — opponent facing wrong (verbatim)
"You have the opponent facing in the wrong direction from the source why do
you keep bringing stuff in from the source wrong you need to correct that
and make a gate so you stop doing the things wrong so I stop having to
correct you."
