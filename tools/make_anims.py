"""Original five-hit combo, dash, air attack and idle for the Mountain Guard Spear.
Edit the key poses below, then run:  python3 make_anims.py
Space: +X right, +Y forward, +Z up (blocks). Angles in degrees."""
import json, os, numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'src/main/resources/assets/stoneguard/animmodels/animations/biped')
SK = json.load(open(HERE + '/skeleton.json'))
BIND = {k: np.array(v['bind']).reshape(4, 4) for k, v in SK.items()}
PAR = {k: v['parent'] for k, v in SK.items()}
ORDER = list(BIND)
SPEAR_LOCAL = np.array([0, -.174, -.985]); SPEAR_LOCAL /= np.linalg.norm(SPEAR_LOCAL)
GRIP_LOCAL = np.array([0, .0875, -.049])

def unit(v): v = np.array(v, float); return v / (np.linalg.norm(v) + 1e-12)
def rx(a): a = np.radians(a); return np.array([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]])
def rz(a): a = np.radians(a); return np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]])
def mat(R, p=(0, 0, 0)): M = np.eye(4); M[:3, :3] = R; M[:3, 3] = p; return M
def basis(a, b):
    a = unit(a); b = np.array(b, float); b = unit(b - a * (a @ b)); return np.column_stack([a, b, np.cross(a, b)])

def two_bone(start, target, chord_local, joint_local, pole):
    """World rotation of the upper bone so that chord_local points at target and the joint bends toward pole."""
    return basis(target - start, pole) @ basis(chord_local, joint_local - chord_local * (joint_local @ chord_local) / (chord_local @ chord_local)).T

def bend_for(dist, a, b, offset):
    c = np.clip((dist * dist - a * a - b * b) / (2 * a * b), -1, 1)
    return max(0.0, np.degrees(np.arccos(c)) - offset)

def solve(p, errors=None):
    W, L = {}, {}
    def put(n, world):
        W[n] = world; L[n] = world if PAR[n] is None else np.linalg.inv(W[PAR[n]]) @ world
    def fixed(n, local=None):
        L[n] = BIND[n] if local is None else local; W[n] = W[PAR[n]] @ L[n]
    root_bind = BIND['Root'][:3, :3]
    yaw, twist, lean = p['yaw'], p['twist'], p['lean']
    put('Root', mat(rz(yaw) @ root_bind, p['root']))
    for n, y, l in (('Torso', yaw + twist * .4, lean * .6), ('Chest', yaw + twist, lean)):
        put(n, mat(rz(y) @ rx(-l) @ root_bind, (W[PAR[n]] @ BIND[n])[:3, 3]))
    head_yaw = (yaw + twist) * .2
    put('Head', mat(rz(head_yaw) @ rx(-lean * .3) @ root_bind, (W['Chest'] @ BIND['Head'])[:3, 3]))
    for s in 'RL': fixed('Shoulder_' + s)

    n_flat = unit(p['n']); d = unit(p['d'])
    if abs(n_flat @ d) > .98: n_flat = unit((1, 0, .2))
    xl = np.array([1.0, 0, 0])
    tool_rot = basis(d, n_flat) @ basis(SPEAR_LOCAL, xl).T
    root_xy = np.array([p['root'][0], p['root'][1], 0])
    grip = root_xy + p['g']

    def arm(side, goal_grip, rot, sgn):
        shoulder = (W['Shoulder_' + side] @ BIND['Arm_' + side])[:3, 3]
        target = goal_grip - rot @ GRIP_LOCAL
        dist = np.linalg.norm(target - shoulder)
        off = np.degrees(np.arccos(BIND['Hand_' + side][1, 1]))
        th = bend_for(min(dist, .572), .3, .273, off)
        hand_local = BIND['Hand_' + side] @ mat(rx(th))
        chord = np.array([0, .3, 0]) + hand_local[:3, :3] @ [0, .273, 0]
        pole = rz(yaw + twist) @ np.array([sgn * .8, -.5, -.6])
        put('Arm_' + side, mat(two_bone(shoulder, target, chord, np.array([0, .3, 0]), pole), shoulder))
        fixed('Hand_' + side, hand_local)
        fixed('Elbow_' + side, BIND['Elbow_' + side] @ mat(np.eye(3), (0, 0, -.15 * min(th, 100) / 90)))
        tool_pos = (W['Hand_' + side] @ BIND['Tool_' + side])[:3, 3]
        put('Tool_' + side, mat(rot, tool_pos))
        miss = max(0.0, dist - .573)
        return miss

    miss_r = arm('R', grip, tool_rot, 1)
    real_grip = (W['Tool_R'] @ np.append(GRIP_LOCAL, 1))[:3]
    # the left hand slides along the shaft to the closest point it can actually reach
    sl = (W['Shoulder_L'] @ BIND['Arm_L'])[:3, 3]
    ks = np.linspace(-.7, .6, 131)
    cost = [max(0, np.linalg.norm(real_grip + d * k - tool_rot @ GRIP_LOCAL - sl) - .56) * 10 + abs(k - p['k']) * .12 + (10 if abs(k) < .2 else 0) for k in ks]
    k = ks[int(np.argmin(cost))]
    miss_l = arm('L', real_grip + d * k, tool_rot, -1)

    for side, key, sgn in (('R', 'fr', 1), ('L', 'fl', -1)):
        hip = (W['Root'] @ BIND['Thigh_' + side])[:3, 3]
        foot = np.array(p[key], float)
        dist = np.linalg.norm(foot - hip)
        th = bend_for(min(dist, .749), .375, .375, 0)
        chord = np.array([0, .375 + .375 * np.cos(np.radians(th)), -.375 * np.sin(np.radians(th))])
        pole = rz(yaw * .5) @ np.array([sgn * .15, 1, 0])
        put('Thigh_' + side, mat(two_bone(hip, foot, chord, np.array([0, .375, 0]), pole), hip))
        fixed('Leg_' + side, BIND['Leg_' + side] @ mat(rx(-th)))
        fixed('Knee_' + side, BIND['Knee_' + side] @ mat(np.eye(3), (0, 0, -.1 * min(th, 100) / 90)))
    if errors is not None: errors.append((miss_r, miss_l))
    return W, L

FIELDS = ('root', 'yaw', 'twist', 'lean', 'g', 'd', 'n', 'k', 'fr', 'fl')
def K(t, **kw): kw['t'] = t; return kw

def sample(keys, t):
    full, cur = [], {}
    for key in keys:
        cur = {**cur, **key}; full.append(cur)
    if t >= full[-1]['t']: return full[-1]
    i = max(i for i, key in enumerate(full) if key['t'] <= t + 1e-9)
    a, b = full[i], full[i + 1]
    u = (t - a['t']) / (b['t'] - a['t']); u = u * u * (3 - 2 * u)
    out = {f: np.array(a[f], float) * (1 - u) + np.array(b[f], float) * u for f in FIELDS}
    for f in ('d', 'n'): out[f] = unit(out[f])
    return out

# ---- stance shared by every move ------------------------------------------------
UP = (0, 0, 1); SIDE = (1, 0, 0)
GUARD = dict(root=(0, 0, .70), yaw=-30, twist=-10, lean=8, g=(.34, .02, .95), d=(-.18, .9, .34), n=UP, k=.45,
             fr=(.22, -.24, .02), fl=(-.18, .24, .02))

def move(y0=0.0, **kw):
    """A pose shifted y0 blocks forward, feet included."""
    p = dict(kw)
    for f in ('root', 'fr', 'fl'):
        if f in p: p[f] = (p[f][0], p[f][1] + y0, p[f][2])
    return p

ANIMS = {
 # 1: low-stance lunge thrust
 'guard_auto1': [K(0, **GUARD),
   K(.20, root=(0, -.04, .66), yaw=-55, twist=-15, lean=6, g=(.36, -.22, 1.08), d=(-.05, 1, .05), k=.5),
   K(.32, root=(0, .55, .58), yaw=-10, twist=15, lean=24, g=(.22, .50, 1.14), d=(-.02, 1, .0), k=-.4, fl=(-.18, .95, .02), fr=(.22, .0, .02)),
   K(.55, root=(0, .58, .60), lean=20, g=(.23, .46, 1.12)),
   K(.90, **move(.6, **GUARD))],
 # 2: rising diagonal cut, low left to high right
 'guard_auto2': [K(0, **GUARD),
   K(.20, root=(0, 0, .62), yaw=20, twist=30, lean=22, g=(.02, .24, .92), d=(-.85, .25, -.45), n=(.4, .3, .87), k=-.4),
   K(.30, root=(0, .28, .66), yaw=-10, twist=0, lean=10, g=(.22, .42, 1.12), d=(-.1, 1, .1), n=(-.6, 0, .8), fr=(.22, .1, .02)),
   K(.42, root=(0, .42, .72), yaw=-35, twist=-30, lean=-4, g=(.48, .14, 1.45), d=(.6, .35, .72), n=(-.7, .2, .7), fl=(-.18, .62, .02)),
   K(.62, g=(.48, .12, 1.45), d=(.62, .25, .74)),
   K(.95, **move(.42, **GUARD))],
 # 3: two quick thrusts, high then low
 'guard_auto3': [K(0, **GUARD),
   K(.16, root=(0, 0, .68), yaw=-50, twist=-10, lean=2, g=(.34, -.14, 1.26), d=(-.05, 1, 0), k=.5),
   K(.27, root=(0, .30, .66), yaw=-15, twist=10, lean=12, g=(.24, .46, 1.30), d=(-.04, 1, .02), k=-.4, fl=(-.18, .60, .02)),
   K(.40, root=(0, .30, .63), yaw=-50, twist=-12, lean=8, g=(.34, -.08, .98), d=(-.03, 1, .03), k=.5),
   K(.52, root=(0, .66, .57), yaw=-8, twist=18, lean=26, g=(.22, .50, .92), d=(-.02, 1, -.02), k=-.4, fl=(-.18, 1.05, .02), fr=(.22, .24, .02)),
   K(.72, root=(0, .66, .60), lean=20),
   K(1.05, **move(.66, **GUARD))],
 # 4: wide level sweep from right to left
 'guard_auto4': [K(0, **GUARD),
   K(.26, root=(0, 0, .60), yaw=-55, twist=-45, lean=12, g=(.46, -.08, 1.10), d=(.75, -.65, .08), n=UP, k=.45),
   K(.34, root=(0, .16, .58), yaw=-20, twist=-15, g=(.40, .30, 1.10), d=(.9, .42, .0), k=-.4),
   K(.42, root=(0, .30, .58), yaw=10, twist=10, g=(.14, .46, 1.10), d=(-.05, 1, -.02), fl=(-.2, .55, .02)),
   K(.52, root=(0, .36, .60), yaw=35, twist=35, g=(-.08, .34, 1.12), d=(-.98, .15, .02), fr=(.3, .0, .02)),
   K(.72, yaw=40, twist=40, g=(-.08, .24, 1.10), d=(-.85, -.5, .05)),
   K(1.10, **move(.36, **GUARD))],
 # 5: heavy overhead slam, the finisher
 'guard_auto5': [K(0, **GUARD),
   K(.24, root=(0, -.05, .66), yaw=-15, twist=0, lean=0, g=(.24, .16, 1.42), d=(0, .35, .94), n=SIDE, k=-.35),
   K(.42, root=(0, .05, .74), lean=-14, g=(.22, -.02, 1.66), d=(0, -.6, .8)),
   K(.52, root=(0, .42, .72), lean=8, g=(.20, .30, 1.62), d=(0, .55, .83), fl=(-.2, .60, .12)),
   K(.60, root=(0, .72, .50), yaw=-18, lean=36, g=(.18, .50, .86), d=(0, .92, -.39), fl=(-.2, 1.05, .02), fr=(.26, .28, .02)),
   K(.98, lean=32, g=(.18, .48, .84)),
   K(1.35, **move(.72, **GUARD))],
 # sprint attack: long gliding stab
 'guard_dash': [K(0, **GUARD),
   K(.22, root=(0, .45, .60), yaw=-55, twist=-12, lean=20, g=(.34, -.18, 1.02), d=(-.05, 1, .02), k=.5, fr=(.22, .2, .02), fl=(-.18, .8, .02)),
   K(.34, root=(0, 1.55, .55), yaw=-12, twist=14, lean=34, g=(.22, .50, 1.06), d=(-.02, 1, -.01), k=-.4, fr=(.22, 1.1, .14), fl=(-.18, 2.0, .02)),
   K(.48, root=(0, 2.40, .55), fr=(.24, 1.9, .02), fl=(-.18, 2.85, .02)),
   K(.75, root=(0, 2.55, .60), lean=24),
   K(1.15, **move(2.55, **GUARD))],
 # jump attack: downward plunge
 'guard_airslash': [K(0, **GUARD),
   K(.18, root=(0, 0, .78), yaw=-20, twist=0, lean=-6, g=(.24, .06, 1.58), d=(0, .3, .95), n=SIDE, k=-.35, fr=(.2, -.2, .3), fl=(-.18, .14, .34)),
   K(.30, root=(0, .10, .72), lean=20, g=(.22, .46, 1.22), d=(0, .9, -.1)),
   K(.40, root=(0, .14, .60), lean=34, g=(.20, .46, .90), d=(0, .72, -.69), fr=(.22, -.2, .1), fl=(-.2, .34, .1)),
   K(.55, lean=30),
   K(.80, **move(.14, **GUARD))],
 # idle: spear resting upright at the right side, slow breathing
 'hold_guard_spear': [K(0, root=(0, 0, .755), yaw=-8, twist=0, lean=2, g=(.50, .14, 1.00), d=(.04, .03, 1), n=(0, 1, 0), k=-.3, fr=(.17, -.04, .02), fl=(-.17, .06, .02)),
   K(1.2, root=(0, 0, .742), lean=4, g=(.50, .14, .99)), K(2.4, root=(0, 0, .755), lean=2, g=(.50, .14, 1.00))],
}

def export(name, keys):
    sub = 'living' if name.startswith('hold') else 'combat'
    end = keys[-1]['t']; times = sorted({round(i / 30, 4) for i in range(int(end * 30) + 1)} | {k['t'] for k in keys})
    errors = []
    frames = [solve(sample(keys, t), errors)[1] for t in times]
    data = {'animation': [{'name': j, 'time': times, 'transform': [[round(float(x), 6) for x in f[j].ravel()] for f in frames]} for j in ORDER]}
    os.makedirs(f'{OUT}/{sub}', exist_ok=True)
    if name == 'hold_guard_spear':
        # idle keeps only the hands on the weapon side; the left arm hangs free
        for a in data['animation']:
            if a['name'] in ('Arm_L', 'Hand_L', 'Tool_L', 'Elbow_L'):
                a['transform'] = [[round(float(x), 6) for x in BIND[a['name']].ravel()]] * len(times)
        arm = next(a for a in data['animation'] if a['name'] == 'Arm_L')
        relaxed = BIND['Arm_L'] @ mat(rx(0))
        down = basis((0, 0, -1), (0, 1, 0)) @ basis((0, 1, 0), (0, 0, 1)).T
        sh = solve(sample(keys, 0))[0]['Shoulder_L']
        relaxed = np.linalg.inv(sh) @ mat(rz(0) @ down, (sh @ BIND['Arm_L'])[:3, 3])
        arm['transform'] = [[round(float(x), 6) for x in relaxed.ravel()]] * len(times)
    json.dump(data, open(f'{OUT}/{sub}/{name}.json', 'w'), separators=(',', ':'))
    r = max(e[0] for e in errors); l = max(e[1] for e in errors)
    print(f'{name:18s} frames={len(times):3d} right_arm_miss={r:.2f} left_arm_miss={0 if name.startswith("hold") else l:.2f}')

def preview(path):
    W_, H_ = 260, 300
    sheet = Image.new('RGB', (W_ * 6, H_ * len(ANIMS)), (232, 228, 220)); d = ImageDraw.Draw(sheet)
    view = rx(-78) @ rz(-55)   # three-quarter view from the front right
    for row, (name, keys) in enumerate(ANIMS.items()):
        end = keys[-1]['t']
        picks = [keys[i]['t'] for i in range(len(keys))]
        while len(picks) < 6: picks.append(end)
        if len(picks) > 6: picks = picks[:5] + [end]
        for col, t in enumerate(picks[:6]):
            p = sample(keys, t); W = solve(p)[0]
            def pr(v):
                q = view @ (np.array(v) - [p['root'][0], p['root'][1], .9]); return (col * W_ + W_ / 2 + q[0] * 85, row * H_ + H_ / 2 - q[1] * 85)
            def line(a, b, c, w=5): d.line([pr(a), pr(b)], fill=c, width=w)
            for a, b in (('Root', 'Torso'), ('Torso', 'Chest'), ('Chest', 'Head')): line(W[a][:3, 3], W[b][:3, 3], (50, 50, 60), 9)
            for s, c in (('R', (190, 60, 50)), ('L', (50, 90, 180))):
                sh = W['Arm_' + s][:3, 3]; line(W['Chest'][:3, 3] + (0, 0, .35), sh, c); line(sh, W['Hand_' + s][:3, 3], c); line(W['Hand_' + s][:3, 3], W['Tool_' + s][:3, 3], c)
                line(W['Root'][:3, 3], W['Thigh_' + s][:3, 3], c); line(W['Thigh_' + s][:3, 3], W['Leg_' + s][:3, 3], c, 7); line(W['Leg_' + s][:3, 3], (W['Leg_' + s] @ [0, .375, 0, 1])[:3], c, 7)
            h = pr(W['Head'][:3, 3] + W['Head'][:3, 1] * .2); d.ellipse([h[0] - 16, h[1] - 16, h[0] + 16, h[1] + 16], outline=(50, 50, 60), width=4)
            g = (W['Tool_R'] @ np.append(GRIP_LOCAL, 1))[:3]; s = W['Tool_R'][:3, :3] @ SPEAR_LOCAL
            line(g - s * .9, g + s * 1.0, (110, 70, 40), 4); line(g + s * 1.0, g + s * 1.55, (20, 150, 130), 9)
            d.text((col * W_ + 6, row * H_ + 6), f'{name} t={t:.2f}', fill=(0, 0, 0))
    sheet.save(path)

for name, keys in ANIMS.items(): export(name, keys)
preview('/tmp/preview_anims.png')
