# SETUP GATE (permanent, Dec 18 2026)
Owner: Dropkick 11 setup/world-space was off from source; audit all,
fix only source-proven broken, leave correct untouched. No blanket fixes.
Per paired entry, recorded formulation must pass ALL:
1. sep0 >= 0.05 (coincident start = placement dropped/wrong; warn <0.30).
2. contact_min <= 0.35, named striking pair + contact frame + relative
   pelvis recorded (clean p50 0.059, p95 0.21, p99 0.284).
3. NOT (pelvis_sep_min < 0.10 AND frames_lt010 >= 12). Brief close pelvis
   in grapple/fall/both-down is warn, not fail.
4. Contact-frame relative pelvis outside clean envelope = warn +
   formulation comparison, never auto-flip. face0 both>65 = warn only
   (Dropkick 11 proves face0 alone must never flip a formulation).
5. Formulation change ONLY if current fails 1-3 AND a file-given alternative
   (J_Opponent rigid either direction, J_Opponent translation-only, raw
   shared-space sep0_xz>=0.30) passes 1-3, contact improves >=0.05,
   pelvis_sep_min>=0.08. Anim-origin/coincident overlays never count.
Fail with no fixing formulation = UNRESOLVED/quarantined, named, not shown.
Proof reels must use rebuilt placed guides, never raw-overlay guides.
