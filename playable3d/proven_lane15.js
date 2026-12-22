/* Lane1 proven-guide registry (2026-12-22). Only guides that passed the
   lane1 visual proof sweep WITH real frame data held locally are listed as
   proven. Queue53 pass set (21) is quarantined by slot: identities/frames
   were not in the local copy and GitHub reads stopped on HTTP 429; they
   must not be presented as proven or playable from this registry.
   Proof: proof/dec22-lane15-queue53-sweep/ (sweep.json + contact SVGs).
   — Muse Cape (lane1/5 visual-proof+adapter) */
window.LANE15_PROVEN = {
  spear4: {name: 'Spear 4', move_id: 'motion_42596', frames: 34,
           proof: 'proof/dec22-lane15-queue53-sweep/spear4-contact.svg'},
  rev938: {name: 'Reversal - Running Spear to Opp on Apron',
           move_id: 'motion_938', frames: 67,
           proof: 'proof/dec22-lane15-queue53-sweep/rev938-contact.svg'}
};
window.LANE15_QUEUE53_QUARANTINE = ["queue53-pair-pass-01", "queue53-pair-pass-02", "queue53-pair-pass-03", "queue53-pair-pass-04", "queue53-pair-pass-05", "queue53-pair-pass-06", "queue53-pair-pass-07", "queue53-pair-pass-08", "queue53-pair-pass-09", "queue53-pair-pass-10", "queue53-pair-pass-11", "queue53-pair-pass-12", "queue53-single-pass-01", "queue53-single-pass-02", "queue53-single-pass-03", "queue53-single-pass-04", "queue53-single-pass-05", "queue53-single-pass-06", "queue53-single-pass-07", "queue53-single-pass-08", "queue53-single-pass-09"];
/* Keys actually present in the loaded guide registry (guides.js). */
window.lane15ProvenKeys = function () {
  var reg = window.GUIDES || {};
  return Object.keys(window.LANE15_PROVEN).filter(function (k) { return !!reg[k]; });
};
if (window.console) console.log('[lane15] proven guides:', window.lane15ProvenKeys(),
  '| queue53 quarantined slots:', window.LANE15_QUEUE53_QUARANTINE.length);
