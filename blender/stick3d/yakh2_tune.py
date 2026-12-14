# yakh2 tuning: positions + all camera shots. yakh2.py runs this at the end of its setup; the serve loop can
# run it again (exec exec(open('yakh2_tune.py').read())) to try new framing without rebuilding the scene.
if BROKEN != 5:
    STEPS[BROKEN].matrix_world = STEP0; BROKEN = 5; STEP0 = STEPS[BROKEN].matrix_world.copy()
def ash_stair(t):                                  # reaches the old step 5 at BREAK
    return min(BROKEN + 0.0, max(-1.0, (t - DOWN0) / ((BREAK - DOWN0) / (BROKEN + 1.0)) - 1.0))
BOY_AT = (-6.42, 0.38)                             # kneeling under the staircase
ASH_KNEEL = (-5.62, 0.3)
if "_boy_old" not in globals(): _boy_old = boy_layers
def boy_layers(t):
    if t < GRAB - 0.6:                             # reaching for the stair foot (the hand of Part 1's last shot)
        return [(1.0, "pushing_2", 0.9, BOY_AT, math.pi, False)]
    if t < TOUCH1 + 2.0:
        return seq_layers([(GRAB - 0.6, "pushing_2", 0.9, BOY_AT, math.pi, False),
                           (GRAB - 0.3, "pushing_2", GRAB - 0.9, BOY_AT, math.pi / 2, False)], t, blend=0.3)
    return _boy_old(t)
if "_ash_old" not in globals(): _ash_old = ash_layers
def ash_layers(t):
    if GRAB + 3.0 <= t < SWEEP0 + 3:
        seq = [(GRAB + 3.0, "kneeling_idle", GRAB + 3.0, path([ASH_LIE, ASH_KNEEL], GRAB + 3.0, GRAB + 5.0), -math.pi / 2, True),
               (TOUCH0 - 1.5, "pushing_2", TOUCH0 - 1.5, ASH_KNEEL, -math.pi / 2, False),
               (TOUCH1 + 1.0, "kneeling_idle", TOUCH1 + 1.0, ASH_KNEEL, -math.pi / 2, True)]
        if t < GRAB + 3.45:
            return [(1 - smooth(GRAB + 3.0, GRAB + 3.45, t), *_ash_old(GRAB + 2.99)[0][1:]),
                    (smooth(GRAB + 3.0, GRAB + 3.45, t), "kneeling_idle", 0.0, ASH_LIE, -math.pi / 2, True)]
        return seq_layers(seq, t, blend=0.45)
    return _ash_old(t)
def lights(t):
    fl = 0.75 + 0.25 * abs(math.sin(t * 17) * math.sin(t * 4.3))
    BULB.data.energy = 70 * fl if t < SLAM + 0.3 else 70 * fl * (0.25 + 0.15 * abs(math.sin(t * 29)))
    _be.inputs["Strength"].default_value = BULB.data.energy * 0.12
    HATCHL.data.energy = 60.0 * (1 - smooth(SLAM - 0.1, SLAM + 0.15, t))
    warm = smooth(BURST, BURST + 0.15, t)
    flash = math.exp(-max(0.0, t - BURST) * 2.5) if t >= BURST else 0.0
    BOILL.data.energy = warm * (140 + 120 * abs(math.sin(t * 19))) + 700 * flash
    _em.inputs["Strength"].default_value = warm * (6 + 3 * abs(math.sin(t * 23))) + 15 * flash
    h = CH["machi"].wp("RightHand"); tgt = torch_target(t)
    d = (tgt - h).normalized(); TORCH.location = h + d * 0.12; TORCH.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    TBODY.location = h + d * 0.05; TBODY.rotation_euler = d.to_track_quat("Z", "Y").to_euler()

def fwd(n):                                        # the way a character's chest faces
    ch = CH[n]; up = (ch.wp("Spine2") - ch.wp("Hips")).normalized()
    side = (ch.wp("RightArm") - ch.wp("LeftArm")).normalized()
    return up.cross(side).normalized(), side
def front(n, b, dist, h=0.0, sd=0.0, lens=40, tgt_h=0.0):
    f, s = fwd(n); p = bone(n, b) if b != "head" else head(n)
    look(p + f * dist + V(0, 0, h) + s * sd, p + V(0, 0, tgt_h), lens)
SHOTS.clear()
# 1. the hand at the stair foot; Ash above; down the stairs; the step breaks; the fall
shot(0, 4, lambda u, t: look(V(-5.55, 1.3, BD + 0.3), bone("boy", "RightHand") + V(0, 0.05, 0), 38 + 10 * u))
shot(4, 10, lambda u, t: (look(V(STAIR_X + 0.55, HY0 - 1.35, 1.35), V(STAIR_X, step_y(2), step_z(2)), 30), LAST.update(nohide=True)))
shot(10, 20, lambda u, t: (look(V(-4.5, -0.2, BD + 1.3), V(STAIR_X, step_y(1), step_z(1) + 0.4), 26), LAST.update(nohide=True)))
shot(20, BREAK - 0.3, lambda u, t: look(V(STAIR_X + 0.75, step_y(BROKEN) + 0.35, step_z(BROKEN) + 0.05),
                                        V(STAIR_X, step_y(BROKEN), step_z(BROKEN) + 0.15), 32))
shot(BREAK - 0.3, LIE + 1.0, lambda u, t: look(V(-4.1, 1.1, BD + 1.3), V(-5.6, 0.1, BD + 0.9 - 0.5 * u), 24))
shot(LIE + 1.0, GRAB - 2.0, lambda u, t: look(head("ash") + V(0.25, 0.15, 0.75), head("ash"), 38))
shot(GRAB - 2.0, GRAB + 1.5, lambda u, t: look(V(-5.5, -0.45, BD + 0.3), V(-6.0, 0.3, BD + 0.1), 30))      # the hand comes out
shot(GRAB + 1.5, GRAB + 4.0, lambda u, t: look(head("ash") + V(0.65, -0.25, 0.05), head("ash"), 45))
shot(GRAB + 4.0, M_DOWN1, lambda u, t: look(V(-5.2, -0.6, BD + 0.75), V(-6.35, 0.4, BD + 0.45), 30))       # the boy under the stairs
shot(M_DOWN1, TOUCH0, lambda u, t: look(V(-5.85, -0.15, BD + 0.55), head("boy"), 45))
shot(TOUCH0, TOUCH0 + 6, lambda u, t: look(V(-6.1, -0.75, BD + 0.3), (bone("ash", "RightHand") + bone("boy", "LeftUpLeg")) / 2, 38))
shot(TOUCH0 + 6, TOUCH1 + 1, lambda u, t: look(V(-7.35, 0.0 + 0.1 * u, BD + 0.35), bone("boy", "LeftLeg"), 36))
shot(TOUCH1 + 1, SWEEP0, lambda u, t: look(V(-4.3, -1.3, BD + 1.6), V(-6.0, 0.3, BD + 0.6), 28))
# 2. the torch finds the father; the finger
shot(SWEEP0, SEE, lambda u, t: look(head("machi") + V(0.35, 0.45, 0.1), torch_target(t), 30))
shot(SEE, SEE + 4, lambda u, t: look(V(-5.2 - 0.5 * u, -3.7, BD + 1.25), head("baba"), 45))
shot(SEE + 4, RUN0, lambda u, t: front("machi", "head", 0.8, 0.0, 0.15, 42))
shot(RUN0, RUN1, lambda u, t: look(V(-7.9, -2.4, BD + 1.6), head("machi"), 28))
shot(RUN1, HANDS - 0.6, lambda u, t: look(V(-5.2, -5.3, BD + 1.4), (head("machi") + head("baba")) / 2, 32))
shot(HANDS - 0.6, CRACK + 1.2, lambda u, t: look(V(-6.65, -3.35, BD + 1.25),
                                               (bone("baba", "LeftHand") + bone("machi", "RightHand")) / 2, 40))
shot(CRACK + 1.2, CRACK + 2.6, lambda u, t: look(FINGER.location + V(0.35, 0.45, 0.3) if not FINGER.hide_render else SHARDS[0].location + V(0.35, 0.45, 0.3),
                                               SHARDS[0].location if not SHARDS[0].hide_render else FINGER.location, 45))
shot(CRACK + 2.6, A_RUN0 + 0.5, lambda u, t: front("machi", "head", 0.75, 0.0, -0.2, 40))
shot(A_RUN0 + 0.5, A_RUN1 + 3.5, lambda u, t: look(V(-4.3, -2.8, BD + 1.5), V(-6.0, -4.1, BD + 1.0), 28))
# 3. the palm on the chest
shot(A_RUN1 + 3.5, PALM0 + 2, lambda u, t: look(V(-5.4, -5.6, BD + 1.4), V(-6.7, -4.45, BD + 1.0), 30))
shot(PALM0 + 2, PALM0 + 9, lambda u, t: look(V(-6.75, -3.65, BD + 1.25), bone("baba", "Spine2"), 40))
shot(PALM0 + 9, PALM0 + 15, lambda u, t: look(V(-6.55, -3.8, BD + 0.95), bone("baba", "Spine2") + V(0, 0, -0.1), 34))
shot(PALM0 + 15, PALM1, lambda u, t: front("baba", "head", 0.9, 0.05, -0.35, 45))
shot(PALM1, LOOKH0, lambda u, t: front("machi", "head", 0.8, 0.0, 0.2, 42))
shot(LOOKH0, LOOKH1, lambda u, t: front("ash", "Spine2", 1.0, 0.25, 0.1, 36, -0.15))
shot(LOOKH1, SLAM - 0.2, lambda u, t: look(V(-4.6, -2.6, BD + 1.5), head("ash"), 30))
# 4. the slam, the frost, the catch
shot(SLAM - 0.2, SLAM + 2.0, lambda u, t: look(V(-5.3, 1.0, BD + 0.5), V(STAIR_X, HY0 + 0.4, -0.05), 24))
shot(SLAM + 2.0, POUR0 + 4, lambda u, t: look(V(-4.4, -2.0, BD + 1.6), V(-5.6, -3.6, BD + 1.2), 28))
shot(POUR0 + 4, STUMBLE0, lambda u, t: look(V(-5.0, -2.8, BD + 0.3), V(-5.8, 0.8, BD + 0.0), 26))
shot(STUMBLE0, CATCH - 2.0, lambda u, t: look(V(-4.2, -4.9, BD + 1.0), head("boy"), 30))
shot(CATCH - 2.0, CATCH + 1.0, lambda u, t: look(V(-8.3, -2.6, BD + 1.4), V(-6.8, -4.2, BD + 0.8), 26))
shot(CATCH + 1.0, CATCH + 4.0, lambda u, t: look(V(-8.3, -2.6, BD + 1.4), head("boy"), 36))
shot(CATCH + 4.0, VALVE0, lambda u, t: look(V(-4.6, -3.4, BD + 1.4), V(-6.2, -4.8, BD + 1.0), 28))
# 5. the gas, the flame, the sleeve, the father wakes
shot(VALVE0, VALVE0 + 6, lambda u, t: look(V(BX + 1.1, BY + 1.6, BD + 1.25), VALVE.location.copy(), 38))
shot(VALVE0 + 6, BURST - 0.2, lambda u, t: front("ash", "head", 0.8, 0.0, 0.2, 42))
shot(BURST - 0.2, BURST + 1.5, lambda u, t: look(V(-4.6, -3.7, BD + 1.2), V(BX, BY, BD + 0.7), 24))
shot(BURST + 1.5, FIRE1 + 0.5, lambda u, t: look(V(-3.8, -3.6, BD + 1.5), bone("ash", "RightForeArm"), 30))
shot(FIRE1 + 0.5, WAKE - 1, lambda u, t: front("baba", "head", 1.1, 0.05, 0.3, 42))
shot(WAKE - 1, WAKE + 6, lambda u, t: front("baba", "head", 1.0, 0.0, -0.15, 45))
shot(WAKE + 6, TUNNEL - 2, lambda u, t: look(V(-4.5, -3.0, BD + 1.4), V(-6.5, -4.4, BD + 1.0), 26))
# 6. the tunnel
shot(TUNNEL - 2, TUNNEL + 8, lambda u, t: look(V(-4.0, -3.0, BD + 1.3), V((TX0 + TX1) / 2, Y0, BD + 0.75), 30))
shot(TUNNEL + 8, TUNNEL + 16, lambda u, t: front("ash", "head", 0.8, 0.0, 0.2, 42))
shot(TUNNEL + 16, END + 1, lambda u, t: look(V((TX0 + TX1) / 2, Y0 + 2.2 - 2.0 * u, BD + 0.85), V((TX0 + TX1) / 2, Y0 - 3.0, BD + 0.75), 32))

def baba_thaw(t):
    global PALM_PT
    if t < PALM0 + 1.0: return None, -1.0
    if PALM_PT is None or t < PALM0 + 1.3: PALM_PT = CH["baba"].wp("Spine2").copy()
    if t < WAKE: return PALM_PT, 0.08 + 0.17 * smooth(PALM0 + 1.0, PALM1, t) + 0.1 * smooth(BURST, WAKE - 1, t)
    return PALM_PT, 0.55 + 3.0 * smooth(WAKE - 0.5, WAKE + 3.0, t)

_hb0 = globals().get("_hb0") or hide_blockers
def hide_blockers():
    if LAST.get("nohide"):
        while HIDDEN: HIDDEN.pop().hide_render = False
        return
    _hb0()
if "SHOPL" not in globals():
    bpy.ops.object.light_add(type="POINT", location=((HX0 + HX1) / 2 + 0.5, HY0 - 1.5, 2.2)); SHOPL = bpy.context.object
    SHOPL.data.energy = 150; SHOPL.data.color = (1.0, 0.92, 0.8); SHOPL.data.shadow_soft_size = 0.5
def ash_y_stairs(t):
    return HY0 + 0.11 + RUN * ash_stair(t) if t >= DOWN0 else HY0 - 0.3
