#!/usr/bin/env python3
"""M-Endorphin general yaw-direction physics (Dec 18, 2026, lane 1/3).

Owner direction: yaw direction computed generally, never random. Rocket Kick
can yaw either way depending which side of the COM the foot contact line
passes; kicks/dropkicks/midair/coming-down/sliding all covered; opponent
yaw may or may not follow the thrower depending on grip/angle/velocity;
directional input can steer a throw's release/landing side. Source core
intact, procedural bodies only, no Bannon models.

Sign convention (inherited, measured, gated — see yaw_physics.py):
  body-axis yaw phi = atan2(z, x) of pelvis->chest horizontal axis.
  Right-hand angular velocity about +Y gives d(phi)/dt = -omega_y.
  Therefore sign(delta_phi) = -sign((r x J)_y) for every contact.
  All phi_dot / L_phi values below are in the phi convention:
  L_phi = -L_y, phi_dot = L_phi / I_yaw.

Layers, in the order a move passes through them:
  1. CONTACT   sum over simultaneous contact points (both feet, both hands,
               foot+shoulder...): delta_L = sum_i r_i x J_i, r from COM.
               Newton pair: striker gets -J at his r, receiver +J at his.
               Symmetric both-feet contact cancels yaw; one foot offset
               from the COM line does not. Direction flips with the side.
  2. MIDAIR    no external torque about COM (gravity acts at COM), so
               L_phi is conserved; tucking lowers I_yaw and phi_dot rises
               by the same factor, opening out before landing slows it.
               Coming down adds nothing until a contact happens.
  3. LANDING   first mat contact is another r x J (shoulder/hip catches
               first = off-COM normal+friction impulse = yaw kick).
  4. SLIDING   Coulomb friction at asymmetric contact patches: each patch
               force opposes its own slip velocity (v_COM + omega x r_i),
               torque_y = sum_i (r_i x F_i)_y. Symmetric patches / centred
               load => no yaw however fast the slide; one shoulder loaded
               or catching => yaw whose sign follows the loaded side.
  5. COUPLING  opponent yaw following the thrower is a coefficient, not a
               given: kappa(grip, throw angle, relative velocity) in [0,1].
               Tight grip + aligned throw + speed => opponent carries the
               thrower's yaw; early release / cross angle / slow => ~none.
  6. INPUT     directional input rotates the release velocity vector toward
               the input by an authority-scaled angle; opponent landing
               side follows the rotated vector. Same source animation.

Provenance: NO WWE 2K friction/inertia/coupling values are held in searched
repos. mu values are the labelled estimates from yaw_physics.py SURFACES;
inertias, effective masses, kappa shape and input authority are labelled
design/estimate values (RESEARCH_YAW.md). Nothing here is a 2K file value.
"""
import math

G = 9.81
# labelled estimates, same table as m-endorphin-yaw-surfaces-tired-dec18
MU_K = {'mat': 0.55, 'apron': 0.48, 'floor': 0.60, 'concrete': 0.65,
        'post': 0.30, 'ropes': 0.40, 'table': 0.38, 'steps': 0.45}

# trigger thresholds (labelled design values, gated not random)
OMEGA_DEADBAND = 0.35      # rad/s phi_dot below this = settle, no spin event
THETA_TRIGGER_DEG = 15.0   # predicted total |yaw| below this = no-trigger

# labelled yaw inertias (kg m^2), ~90-100 kg body
I_YAW_SUPINE = 26.0        # flat on back, plate M(L^2+W^2)/12
I_YAW_EXTENDED = 18.0      # airborne layout / legs extended
I_YAW_TUCKED = 11.0        # airborne tuck, mass pulled to axis
I_YAW_STANDING = 12.0      # upright twist about vertical axis
K2_SUPINE = 0.26           # I/m for supine friction alpha


# ------------------------------------------------------------------ vectors
def cross(a, b):
    return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])

def rot_xz(v, ang):
    """Rotate xz vector by +ang in phi=atan2(z,x) convention
    (matches build_spin.rotY_about: x'=c x - s z, z'=s x + c z)."""
    c, s = math.cos(ang), math.sin(ang)
    return (c*v[0]-s*v[1], s*v[0]+c*v[1])


# ------------------------------------------------------------------ contact
def contact_yaw(contacts, inertia_yaw):
    """contacts: list of dicts {r:(x,y,z) from COM, J:(x,y,z) impulse ON
    this body, label}. Sums delta_L = sum r_i x J_i (both feet / both
    hands cancel or add exactly as geometry says).
    Returns L (vector), L_y, L_phi=-L_y, phi_dot, per-contact breakdown."""
    L = [0.0, 0.0, 0.0]
    per = []
    for c in contacts:
        Li = cross(c['r'], c['J'])
        for i in range(3):
            L[i] += Li[i]
        per.append(dict(label=c.get('label', ''), r=list(c['r']),
                        J=[round(x, 1) for x in c['J']],
                        L_y=round(Li[1], 2),
                        phi_dot_contrib=round(-Li[1]/inertia_yaw, 3)))
    L_phi = -L[1]
    return dict(L=tuple(L), L_y=L[1], L_phi=L_phi,
                phi_dot=L_phi/inertia_yaw, inertia_yaw=inertia_yaw,
                per_contact=per,
                sign=0 if abs(L_phi) < 1e-9 else (1 if L_phi > 0 else -1))

def strike_impulses(r_striker, r_receiver, strike_vel_xz, m_eff, transfer):
    """One strike contact, Newton pair. J_mag = m_eff*|v|*transfer along
    strike direction on the receiver, opposite on the striker. Each body
    yaws by its OWN r x J, so striker and receiver can yaw opposite ways
    from the same contact. Returns (J_on_striker, J_on_receiver) 3-vectors."""
    speed = math.hypot(*strike_vel_xz)
    if speed < 1e-9:
        return (0.0, 0.0, 0.0), (0.0, 0.0, 0.0)
    ux, uz = strike_vel_xz[0]/speed, strike_vel_xz[1]/speed
    jm = m_eff*speed*transfer
    return (-jm*ux, 0.0, -jm*uz), (jm*ux, 0.0, jm*uz)

def com_line_offset(r_xz, J_xz):
    """Signed perpendicular distance (m) from COM to the impulse line of
    action. Zero = through COM = no yaw however hard. Sign flips with the
    side the line passes; |offset|*|J| = |L_y| contribution."""
    jm = math.hypot(*J_xz)
    if jm < 1e-9:
        return 0.0
    # L_y = r_z J_x - r_x J_z ; offset = L_y/|J|
    return (r_xz[1]*J_xz[0] - r_xz[0]*J_xz[1])/jm


# ------------------------------------------------------------------- midair
def _smoothstep(u):
    u = min(1.0, max(0.0, u))
    return u*u*(3-2*u)

def midair_yaw(L_phi, t_air, inertia_profile, dt=1.0/480):
    """Angular momentum conserved in flight: phi_dot(t) = L_phi / I(t).
    inertia_profile: list of (t_seconds, I_yaw) knots, smoothstep between
    knots (tuck in, open out). Coming down changes nothing until contact.
    Returns theta_deg, phi_dot at landing, and sampled (t, theta, phi_dot)
    series for applying to frames."""
    knots = sorted(inertia_profile)
    def inertia_at(t):
        if t <= knots[0][0]:
            return knots[0][1]
        for (t0, i0), (t1, i1) in zip(knots, knots[1:]):
            if t <= t1:
                return i0 + (i1-i0)*_smoothstep((t-t0)/max(t1-t0, 1e-9))
        return knots[-1][1]
    theta, t, series = 0.0, 0.0, [(0.0, 0.0, L_phi/inertia_at(0.0))]
    while t < t_air - 1e-12:
        h = min(dt, t_air-t)
        phi_dot = L_phi/inertia_at(t+h/2)
        theta += phi_dot*h
        t += h
        series.append((t, theta, L_phi/inertia_at(t)))
    return dict(theta_deg=math.degrees(theta), theta_rad=theta,
                phi_dot_land=L_phi/inertia_at(t_air),
                phi_dot_start=L_phi/inertia_at(0.0),
                inertia_start=inertia_at(0.0), inertia_land=inertia_at(t_air),
                L_phi=L_phi, series=series)

def friction_alpha(surface, r_eff, k2=K2_SUPINE):
    """Angular deceleration once flat/bridging on a surface:
    alpha = mu_k*g*r_eff/k^2 (r_eff = mean contact-patch radius)."""
    return MU_K[surface]*G*r_eff/k2

def contact_phase_yaw(phi_dot_land, surface='mat', r_eff=0.30, k2=K2_SUPINE):
    """Yaw while mat friction kills phi_dot after landing."""
    alpha = friction_alpha(surface, r_eff, k2)
    theta = math.copysign(phi_dot_land**2/(2*alpha), phi_dot_land) if phi_dot_land else 0.0
    return dict(theta_deg=math.degrees(theta), theta_rad=theta, alpha=alpha,
                stop_s=abs(phi_dot_land)/alpha if alpha else 0.0)

def predict_air_to_rest(L_phi, t_air, inertia_profile, surface='mat',
                        r_eff=0.30, k2=K2_SUPINE):
    """Full prediction: contact L -> midair (tuck) -> landing friction.
    Trigger verdict from the shared thresholds; below = settle only."""
    air = midair_yaw(L_phi, t_air, inertia_profile)
    con = contact_phase_yaw(air['phi_dot_land'], surface, r_eff, k2)
    total = air['theta_deg'] + con['theta_deg']
    triggered = (abs(air['phi_dot_land']) >= OMEGA_DEADBAND
                 and abs(total) >= THETA_TRIGGER_DEG)
    return dict(total_deg=total, theta_air_deg=air['theta_deg'],
                theta_contact_deg=con['theta_deg'], alpha=con['alpha'],
                phi_dot_start=air['phi_dot_start'],
                phi_dot_land=air['phi_dot_land'], triggered=triggered,
                air=air, contact=con)


# ------------------------------------------------------------------ sliding
def sliding_yaw(patches, v_slide_xz, phi_dot0, mass=95.0,
                inertia_yaw=I_YAW_SUPINE, surface='mat', dt=1.0/480,
                t_max=3.0):
    """Yaw while sliding on asymmetric contact patches.
    patches: list of {r_xz:(x,z) in body frame at phi=0, load: fraction of
    body weight, label, optional mu override (a bare shoulder catching
    canvas grips harder than clothing sliding on it)}. v_slide_xz is in
    that same phi=0 frame. Each patch friction force opposes its own slip
    velocity v_COM + omega x r_i (omega_y = -phi_dot), magnitude
    mu_k*load*m*g while slipping. Patch positions rotate with the body.
    Symmetric loads about the slide axis => torque cancels => no yaw.
    One loaded/catching shoulder => yaw, sign from the loaded side.
    Returns theta_deg, stop time/distance, sampled series (t,theta,phi_dot),
    initial torque/alpha for the gate."""
    mu = MU_K[surface]
    vx, vz = float(v_slide_xz[0]), float(v_slide_xz[1])
    phi, phi_dot, t = 0.0, float(phi_dot0), 0.0
    dist = 0.0
    series = [(0.0, 0.0, phi_dot)]
    tau_y0 = None
    while t < t_max:
        if math.hypot(vx, vz) < 0.02 and abs(phi_dot) < 0.02:
            break
        fx = fz = tau_y = 0.0
        for p in patches:
            rx, rz = rot_xz(p['r_xz'], phi)
            # slip velocity at patch: v + omega x r, omega=(0,-phi_dot,0)
            sx = vx - phi_dot*rz
            sz = vz + phi_dot*rx
            sm = math.hypot(sx, sz)
            if sm < 1e-6:
                continue
            fmag = p.get('mu', mu)*p['load']*mass*G
            Fx, Fz = -fmag*sx/sm, -fmag*sz/sm
            fx += Fx; fz += Fz
            tau_y += rz*Fx - rx*Fz          # (r x F)_y
        if tau_y0 is None:
            tau_y0 = tau_y
        # semi-implicit Euler; phi_dot = -omega_y so alpha_phi = -tau_y/I
        vx += fx/mass*dt; vz += fz/mass*dt
        phi_dot += -tau_y/inertia_yaw*dt
        phi += phi_dot*dt
        dist += math.hypot(vx, vz)*dt
        t += dt
        series.append((t, phi, phi_dot))
    return dict(theta_deg=math.degrees(phi), theta_rad=phi, stop_s=t,
                slide_m=dist, phi_dot_end=phi_dot,
                tau_y_initial=tau_y0 or 0.0,
                alpha_phi_initial=-(tau_y0 or 0.0)/inertia_yaw,
                series=series)


# ----------------------------------------------------------------- coupling
def opponent_coupling(grip, throw_angle_deg, rel_velocity, v_ref=6.0):
    """kappa in [0,1]: how much of the thrower's release yaw the opponent
    carries. grip 0..1 (hands still on / locked vs released early),
    throw_angle = angle between throw direction and opponent long axis
    (0 = aligned, 90 = cross-body, no yaw transfer), rel_velocity scales
    how much momentum is there to transfer. Labelled shape:
    kappa = grip * cos^2(angle) * min(1, v/v_ref)."""
    grip = min(1.0, max(0.0, grip))
    ang = math.radians(min(90.0, abs(throw_angle_deg)))
    kappa = grip*(math.cos(ang)**2)*min(1.0, abs(rel_velocity)/v_ref)
    return dict(kappa=kappa, grip=grip, throw_angle_deg=throw_angle_deg,
                rel_velocity=rel_velocity,
                follows=kappa >= 0.35, partial=0.10 <= kappa < 0.35)

def opponent_yaw(thrower_phi_dot, coupling, own_contacts=(),
                 inertia_yaw=I_YAW_EXTENDED):
    """Opponent release phi_dot = kappa*thrower_phi_dot + own r x J term.
    Either term can dominate; both are signed, so an opponent can yaw
    against the thrower if his own contact geometry says so."""
    own = contact_yaw(list(own_contacts), inertia_yaw) if own_contacts else \
        dict(L_phi=0.0, phi_dot=0.0, per_contact=[])
    phi_dot = coupling['kappa']*thrower_phi_dot + own['phi_dot']
    return dict(phi_dot=phi_dot, L_phi=phi_dot*inertia_yaw,
                coupled_phi_dot=coupling['kappa']*thrower_phi_dot,
                own_phi_dot=own['phi_dot'], own=own, coupling=coupling)


# -------------------------------------------------------------------- input
def directional_throw(release_vel_xz, input_xz, authority=0.65):
    """Directional input steers the throw: release velocity direction
    rotates toward the input direction by authority * signed angle between
    them (authority<1 keeps the source move recognisable; 0 = source only).
    Speed preserved. Returns rotated velocity, rotation deg, landing-side
    sign relative to the unsteered throw direction (+1 = input side)."""
    rv = math.hypot(*release_vel_xz); iv = math.hypot(*input_xz)
    if rv < 1e-9 or iv < 1e-9:
        return dict(vel_xz=tuple(release_vel_xz), rotation_deg=0.0,
                    input_angle_deg=0.0, side=0)
    # signed angle release -> input in phi convention
    cross_y = release_vel_xz[1]*input_xz[0] - release_vel_xz[0]*input_xz[1]
    # note: phi increases atan2(z,x); signed angle = atan2(cross_phi, dot)
    cross_phi = release_vel_xz[0]*input_xz[1] - release_vel_xz[1]*input_xz[0]
    dot = release_vel_xz[0]*input_xz[0] + release_vel_xz[1]*input_xz[1]
    ang = math.atan2(cross_phi, dot)
    rot = authority*ang
    vel = rot_xz(release_vel_xz, rot)
    return dict(vel_xz=vel, rotation_deg=math.degrees(rot),
                input_angle_deg=math.degrees(ang),
                side=0 if abs(rot) < 1e-9 else (1 if rot > 0 else -1),
                authority=authority)

def landing_side(throw_dir_xz, landing_offset_xz):
    """Signed lateral landing offset (m) from the throw line; + = left of
    throw direction in phi convention (rot_xz(dir,+90) side)."""
    dm = math.hypot(*throw_dir_xz)
    if dm < 1e-9:
        return 0.0
    left = rot_xz((throw_dir_xz[0]/dm, throw_dir_xz[1]/dm), math.pi/2)
    return landing_offset_xz[0]*left[0] + landing_offset_xz[1]*left[1]


# --------------------------------------------------------------------- gate
def gate_verdict(predicted_deg, measured_deg, triggered, L_phi=None):
    """Shared gate: triggered => sign matches prediction (and -sign(L_y)
    via L_phi), magnitude within 6 deg. Not triggered => measured ~0
    (<=8 deg settle). Returns (verdict_str, sign_ok, err_deg)."""
    sign_ok = (predicted_deg == 0 or measured_deg == 0
               or (predicted_deg > 0) == (measured_deg > 0))
    if L_phi is not None and abs(L_phi) > 1e-9 and abs(measured_deg) > 0.5:
        sign_ok = sign_ok and ((measured_deg > 0) == (L_phi > 0))
    err = abs(abs(measured_deg) - abs(predicted_deg))
    if triggered:
        ok = sign_ok and err <= 6.0
        return ('PASS' if ok else 'FAIL'), bool(sign_ok), err
    ok = abs(measured_deg) <= 8.0
    return ('PASS (no-trigger, yaw~0)' if ok else 'FAIL'), bool(sign_ok), err
