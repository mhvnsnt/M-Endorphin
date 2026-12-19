#!/usr/bin/env python3
"""M-Endorphin damage system prototype (Dec 18 lane 3/3) - SYSTEM PROOF.

Per-region health -> bruise/swelling visual levels -> limb function loss
-> IK strength reduction, plus a joint state machine:
    intact -> strained -> dislocated -> separated
Separation (dismemberment-type extreme) is gated behind extremes_enabled
(default OFF) and renders as wireframe segment separation only - no gore.
Thresholds are OURS (tuning values), modelled on Toribash-style
fracture/dismember thresholds + Euphoria pain/self-preservation behaviour;
no GTA/RAGE solver values are held (see RESEARCH_EXTREMES.md).

Wiring contract for the physics layer:
  ik_strength(region)  0..1 multiplier on IK/grapple/strike force for that limb
  joint_state(joint)   feeds render_lib2 joint_states + physics constraint type
                       intact/strained = stiff constraint (strained: softer,
                       pain behaviour), dislocated = loose constraint + IK
                       strength capped, separated = constraint removed,
                       distal chain becomes free body (Toribash: still
                       controllable joints, no tension across the break)
"""
from dataclasses import dataclass, field

REGIONS = ['head', 'torso', 'armL', 'armR', 'legL', 'legR']
JOINT_REGION = {'shL': 'armL', 'elL': 'armL', 'shR': 'armR', 'elR': 'armR',
                'hipL': 'legL', 'kneeL': 'legL', 'hipR': 'legR', 'kneeR': 'legR',
                'head': 'head'}
# Toribash-style thresholds (ours): cumulative joint stress to change state
STRAIN_AT, DISLOCATE_AT, SEPARATE_AT = 35.0, 75.0, 130.0

@dataclass
class Region:
    health: float = 100.0
    @property
    def bruise(self):  # 0 none, 1 faint, 2 clear, 3 deep
        return 0 if self.health > 82 else 1 if self.health > 62 else 2 if self.health > 38 else 3
    @property
    def swell(self):  # 0..1 visual swelling + stiffness
        return max(0.0, min(1.0, (78.0 - self.health) / 78.0))
    @property
    def function(self):  # 0..1 limb function; floor so a hurt limb still drags
        return max(0.08, min(1.0, self.health / 100.0)) if self.health > 0 else 0.0

@dataclass
class Joint:
    stress: float = 0.0
    state: str = 'intact'  # intact|strained|dislocated|separated

@dataclass
class BodyDamage:
    extremes_enabled: bool = False  # owner gate: separation only when ON
    regions: dict = field(default_factory=lambda: {r: Region() for r in REGIONS})
    joints: dict = field(default_factory=lambda: {j: Joint() for j in JOINT_REGION})
    log: list = field(default_factory=list)

    def apply_hit(self, region, force, kind='strike', joint=None):
        """force ~0..60 per hit (strike 8-25, slam/landing 20-45, weapon/extreme 45+).
        kind scales joint stress: strike 0.5, twist/submission 1.4, slam 0.9."""
        assert region in self.regions, region
        r = self.regions[region]
        r.health = max(0.0, r.health - force)
        ev = [f'{kind} {region} -{force:.0f} -> health {r.health:.0f} bruise {r.bruise} '
              f'function {r.function:.2f} ik {self.ik_strength(region):.2f}']
        if joint:
            ev += self._stress_joint(joint, force * {'strike': .5, 'slam': .9,
                                                     'twist': 1.4, 'extreme': 2.2}.get(kind, .5))
        self.log += ev
        return ev

    def _stress_joint(self, joint, amount):
        j = self.joints[joint]
        if j.state == 'separated':
            return [f'{joint} already separated; stress ignored']
        j.stress += amount
        new = ('separated' if j.stress >= SEPARATE_AT else
               'dislocated' if j.stress >= DISLOCATE_AT else
               'strained' if j.stress >= STRAIN_AT else 'intact')
        if new == 'separated' and not self.extremes_enabled:
            new = 'dislocated'  # gate: cap at dislocation, extremes OFF
            if j.state != new:
                j.state = new
                return [f'{joint} stress {j.stress:.0f}: separation BLOCKED '
                        f'(extremes off) -> dislocated']
            return [f'{joint} stress {j.stress:.0f}: separation blocked (extremes off)']
        if new != j.state:
            old, j.state = j.state, new
            return [f'{joint} stress {j.stress:.0f}: {old} -> {new}']
        return [f'{joint} stress {j.stress:.0f}: {j.state}']

    def relocate(self, joint):
        """Trainer/referee reset: dislocated/strained -> strained, stress halved.
        Separated cannot relocate (match-ending extreme)."""
        j = self.joints[joint]
        if j.state == 'separated':
            return f'{joint} separated: cannot relocate'
        j.state, j.stress = 'strained', j.stress * 0.5
        return f'{joint} relocated -> strained (stress {j.stress:.0f})'

    def ik_strength(self, region):
        """Multiplier for IK/grapple/strike force. Joint state caps it:
        strained <=0.75, dislocated <=0.35, separated = 0 across the break."""
        s = self.regions[region].function
        for jn, reg in JOINT_REGION.items():
            if reg != region:
                continue
            cap = {'intact': 1.0, 'strained': .75, 'dislocated': .35, 'separated': 0.0}[self.joints[jn].state]
            s = min(s, cap)
        return round(s, 3)

    def pain(self):
        """0..1 whole-body pain -> Euphoria-style behaviours: clutch injured
        limb, protect head, slower get-up, fetal guard at high pain."""
        return round(1.0 - sum(r.health for r in self.regions.values()) / (100 * len(REGIONS)), 3)

    def to_overlay(self):
        """render_lib2 damage dict."""
        return {r: {'bruise': self.regions[r].bruise, 'swell': round(self.regions[r].swell, 2)}
                for r in REGIONS}

    def joint_states(self):
        return {j: self.joints[j].state for j in self.joints if self.joints[j].state != 'intact'}

    def summary(self):
        return {r: dict(health=round(self.regions[r].health), bruise=self.regions[r].bruise,
                        swell=round(self.regions[r].swell, 2), function=round(self.regions[r].function, 2),
                        ik=self.ik_strength(r)) for r in REGIONS}

if __name__ == '__main__':
    print('== extremes OFF (default): separation capped at dislocation ==')
    d = BodyDamage()
    for ev in d.apply_hit('armL', 22, 'strike', joint='elL'): print(' ', ev)
    for ev in d.apply_hit('armL', 30, 'twist', joint='elL'): print(' ', ev)   # armbar
    for ev in d.apply_hit('armL', 34, 'twist', joint='elL'): print(' ', ev)
    print(' ', d.relocate('elL'))
    for ev in d.apply_hit('legR', 40, 'slam', joint='kneeR'): print(' ', ev)
    for ev in d.apply_hit('torso', 28, 'slam'): print(' ', ev)
    for ev in d.apply_hit('head', 18, 'strike'): print(' ', ev)
    print(' pain', d.pain(), '| overlay', d.to_overlay())
    print(' joint_states', d.joint_states())
    print('== extremes ON: separation state reachable (wireframe proof) ==')
    e = BodyDamage(extremes_enabled=True)
    for i in range(3):
        for ev in e.apply_hit('armR', 32, 'extreme', joint='elR'): print(' ', ev)
    print(' ik armR', e.ik_strength('armR'), '|', e.relocate('elR'))
    print(' summary', e.summary())
