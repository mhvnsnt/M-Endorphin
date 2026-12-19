#!/usr/bin/env python3
"""M-Endorphin yaw/spin + surface physics system (Dec 18, 2026).

Owner verdict Dec 18 21:10 CST: Rocket Kick spin yawed the WRONG direction;
foot/angle of contact should decide direction. No random spin: trigger only
from computed angular impulse. 21:12: all surfaces/friction/sound/zoning.
21:15: tired + velocity variants all families.

Physics (industry standard, Rapier/Jolt/PhysX apply-impulse-at-point):
  delta_L = r x J        r = contact point - COM, J = impulse on the body
  delta_omega = I^-1 delta_L
  Coulomb friction cone |j_t| <= mu * j_n; kinetic slide decel = mu_k * g
  Supine spin friction: alpha = mu_k * g * r_eff / k^2   (I = m*k^2)
  Spin angle: airborne phase theta_air = omega * t_air (L conserved),
              contact phase theta = omega^2 / (2*alpha)

Sign convention (MEASURED from source joints, documented to stop the
Rocket Kick error recurring):
  body-axis yaw phi = atan2(z, x) of pelvis->chest horizontal axis.
  Right-hand angular velocity about +Y gives d(phi)/dt = -omega_y.
  Therefore sign(delta_phi) = -sign((r x J)_y).  GATE checks this.

Provenance: NO WWE 2K friction/sound/trigger values are held in any repo
searched (see SURFACES_INVENTORY.md). mu/restitution below are labelled
literature estimates (research doc), never file-given 2K values.
"""
import math

G = 9.81
# surface: mu_s, mu_k, restitution e, zone, impact sound, footstep sound
# mu = labelled estimate for body/clothing pair (see RESEARCH.md sources)
SURFACES = {
    'mat': dict(mu_s=0.70, mu_k=0.55, e=0.10, zone='ring canvas inside ropes',
                impact='canvas thump + fabric rustle', step='canvas scuff',
                label='RING MAT (canvas over padding)'),
    'apron': dict(mu_s=0.62, mu_k=0.48, e=0.14, zone='apron canvas over wood, outside ropes',
                  impact='hollow wood-backed thud', step='apron board creak/scuff',
                  label='APRON (canvas over wood)'),
    'floor': dict(mu_s=0.75, mu_k=0.60, e=0.16, zone='ringside floor / mats at ringside',
                  impact='hard floor slap', step='floor squeak/tap',
                  label='RINGSIDE FLOOR'),
    'concrete': dict(mu_s=0.80, mu_k=0.65, e=0.20, zone='exposed concrete / ramp / stage',
                     impact='concrete slap + grit scrape', step='concrete tap',
                     label='CONCRETE'),
    'post': dict(mu_s=0.40, mu_k=0.30, e=0.35, zone='ring post / steps metal (vertical)',
                 impact='metal clang/ring', step='metal clank (steps)',
                 label='RING POST (steel, vertical)'),
    'ropes': dict(mu_s=0.50, mu_k=0.40, e=0.55, zone='ropes (elastic, tensioned)',
                  impact='rope twang + rebound', step='n/a',
                  label='ROPES (elastic)'),
    'table': dict(mu_s=0.50, mu_k=0.38, e=0.28, zone='announce table top (wood, breakable)',
                  impact='hollow wood knock / break crack', step='n/a',
                  label='ANNOUNCE TABLE (wood)'),
    'steps': dict(mu_s=0.55, mu_k=0.45, e=0.30, zone='steel steps (horizontal treads)',
                  impact='steel steps clank', step='metal clank',
                  label='STEEL STEPS'),
}

# trigger thresholds (labelled design values, gated not random)
OMEGA_DEADBAND = 0.35      # rad/s below this = settle, no spin event
THETA_TRIGGER_DEG = 15.0   # predicted total yaw below this = no-trigger

def cross(a, b):
    return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])

def angular_impulse(r, J):
    """delta_L = r x J. Returns (Lx, Ly, Lz)."""
    return cross(r, J)

def yaw_from_impulse(r, J, inertia_yaw):
    """Returns dict: L_y, omega_y, dphi_rate (=-omega_y), sign of delta_phi."""
    L = angular_impulse(r, J)
    omega_y = L[1] / inertia_yaw
    return dict(L=L, L_y=L[1], omega_y=omega_y, dphi_rate=-omega_y,
                sign=0 if abs(omega_y) < 1e-9 else (1 if -omega_y > 0 else -1))

def friction_alpha(surface, r_eff, k2):
    """Angular deceleration of supine/bridging body on surface.
    alpha = mu_k * g * r_eff / k^2. r_eff = mean contact-patch radius
    (bridge on shoulders/head ~0.10-0.16 m; flat supine ~0.30 m)."""
    return SURFACES[surface]['mu_k'] * G * r_eff / k2

def predict_spin(omega_phi, t_air, surface, r_eff, k2):
    """omega_phi = d(phi)/dt at release/contact (signed, rad/s).
    Returns predicted total yaw deg (signed), phases, trigger verdict."""
    alpha = friction_alpha(surface, r_eff, k2)
    theta_air = omega_phi * t_air
    theta_contact = math.copysign(omega_phi**2 / (2*alpha), omega_phi) if omega_phi else 0.0
    total_deg = math.degrees(theta_air + theta_contact)
    triggered = (abs(omega_phi) >= OMEGA_DEADBAND
                 and abs(total_deg) >= THETA_TRIGGER_DEG)
    return dict(alpha=alpha, theta_air_deg=math.degrees(theta_air),
                theta_contact_deg=math.degrees(theta_contact),
                total_deg=total_deg, triggered=triggered,
                stop_s=abs(omega_phi)/alpha if alpha else 0.0)

def slide_distance(v_slide, surface):
    """Coulomb kinetic slide: d = v^2/(2 mu_k g)."""
    return v_slide**2 / (2 * SURFACES[surface]['mu_k'] * G)

def impact_sound(surface, j_n, body_part='back'):
    """Wwise/FMOD principle: discrete surface switch + continuous RTPC
    intensity from normal impulse. Trigger = contact impulse threshold,
    never animation frame alone."""
    s = SURFACES[surface]
    intensity = min(1.0, j_n / 900.0)  # labelled normalisation
    return dict(surface=surface, sound=s['impact'], zone=s['zone'],
                j_n=round(j_n,1), intensity_rtpc=round(intensity,3),
                trigger='j_n>=120 Ns contact threshold' if j_n >= 120 else 'below threshold: no impact voice')

def footstep_sound(surface, foot_speed_down):
    s = SURFACES[surface]
    return dict(surface=surface, sound=s['step'],
                trigger='foot plant: foot_y<0.08m and downward vel crosses 0',
                intensity_rtpc=round(min(1.0, foot_speed_down/3.0),3))
