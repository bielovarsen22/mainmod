"""Builds the original Mountain Guard Spear: OBJ, MTL, texture and a preview image."""
import os, numpy as np
from PIL import Image, ImageDraw
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src/main/resources/assets/stoneguard')
MATS = ['steel', 'edge', 'bronze', 'jade', 'wood', 'cloth']
COL = {'steel': (58, 66, 80), 'edge': (170, 183, 198), 'bronze': (176, 122, 58), 'jade': (38, 178, 150), 'wood': (70, 44, 34), 'cloth': (184, 134, 46)}
V, VT, N, F = [], [], [], []

def face(pts, mat, out):
    """Flat polygon (3 or 4 points); 'out' is a point inside the solid, used to orient the normal."""
    p = np.array(pts, float)
    n = np.cross(p[1] - p[0], p[2] - p[0])
    n /= np.linalg.norm(n) + 1e-12
    if np.dot(n, p.mean(0) - out) < 0:
        p = p[::-1]; n = -n
    i = MATS.index(mat)
    u0, u1 = i / 6 + 0.01, (i + 1) / 6 - 0.01
    uv = [(u0, 0.02), (u1, 0.02), (u1, 0.98), (u0, 0.98)][:len(p)]
    idx = []
    for q, t in zip(p, uv):
        V.append(q); VT.append(t); N.append(n); idx.append(len(V))
    F.append((mat, idx))

def loft(rings, mat, cap=True):
    """rings: list of equal-length point lists."""
    k = len(rings[0])
    for a, b in zip(rings, rings[1:]):
        c = (np.mean(a, 0) + np.mean(b, 0)) / 2
        for i in range(k):
            j = (i + 1) % k
            m = mat[i] if isinstance(mat, list) else mat
            quad = [a[i], a[j], b[j], b[i]]
            u = [quad[0]]
            for q in quad[1:]:
                if all(np.linalg.norm(np.subtract(q, r)) > 1e-6 for r in u): u.append(q)
            if len(u) >= 3: face(u, m, c)
    if cap:
        for r, other in ((rings[0], rings[1]), (rings[-1], rings[-2])):
            c = np.mean(r, 0)
            if max(np.linalg.norm(np.subtract(q, c)) for q in r) < 1e-4: continue
            for i in range(k):
                face([c, r[i], r[(i + 1) % k]], mat[0] if isinstance(mat, list) else mat, np.mean(other, 0))

def ring(y, r, n=8, rz=None):
    return [(r * np.cos(2 * np.pi * i / n + np.pi / n), y, (rz or r) * np.sin(2 * np.pi * i / n + np.pi / n)) for i in range(n)]

def tube(profile, mat, n=8): loft([ring(y, r, n) for y, r in profile], mat)

# y is measured from the grip point, in blocks
tube([(-0.90, 0.001), (-0.80, 0.045), (-0.76, 0.034)], 'bronze', 4)          # butt spike
tube([(-0.76, 0.034), (-0.72, 0.045), (-0.68, 0.045), (-0.66, 0.027)], 'bronze')
tube([(-0.66, 0.027), (0.86, 0.027)], 'wood')
for y in (-0.22, 0.22, 0.56):
    tube([(y - 0.022, 0.029), (y - 0.012, 0.038), (y + 0.012, 0.038), (y + 0.022, 0.029)], 'bronze')
for i in range(9):                                                          # grip wrap
    y = -0.16 + i * 0.038
    tube([(y, 0.028), (y + 0.012, 0.033), (y + 0.024, 0.028)], 'steel')
tube([(0.82, 0.030), (0.86, 0.052), (0.90, 0.040)], 'bronze')

def diamond(y, w, t, z=0.0):   # cross-section: width along Z, thickness along X
    return [(0, y, z + w), (t, y, z), (0, y, z - w), (-t, y, z)]

# stepped "mountain" guard
for y0, y1, w, t in ((0.90, 0.945, 0.115, 0.050), (0.945, 0.985, 0.080, 0.044), (0.985, 1.02, 0.050, 0.038)):
    loft([[(sx * t, y, sz * w) for sx, sz in ((1, 1), (1, -1), (-1, -1), (-1, 1))] for y in (y0, y1)], 'bronze')
for s in (1, -1):                                                           # side prongs
    loft([diamond(0.92, 0.030, 0.026, s * 0.125), diamond(1.02, 0.026, 0.020, s * 0.170), diamond(1.14, 0.001, 0.001, s * 0.178)], 'bronze')
# broad leaf blade with pale cutting edges
prof = [(1.00, 0.040, 0.030), (1.08, 0.070, 0.030), (1.20, 0.118, 0.028), (1.34, 0.100, 0.024), (1.46, 0.062, 0.018), (1.60, 0.001, 0.001)]
def section(y, w, t):
    return [(0, y, w), (t * .7, y, w * .68), (t, y, 0), (t * .7, y, -w * .68), (0, y, -w), (-t * .7, y, -w * .68), (-t, y, 0), (-t * .7, y, w * .68)]
loft([section(*p) for p in prof], ['edge', 'steel', 'steel', 'edge', 'edge', 'steel', 'steel', 'edge'])
for s in (1, -1):
    # bronze spine and jade inlays on both faces
    loft([[(s * t, y, -.007), (s * (t + .007), y, 0), (s * t, y, .007)] for y, t in ((1.02, .030), (1.20, .028), (1.34, .024), (1.50, .014))], 'bronze')
    for cy, hx, hy, hz in ((0.945, .052, .040, .034), (1.13, .034, .060, .024), (1.27, .030, .032, .017)):
        a, b, c, d, tip = (s * hx, cy + hy, 0), (s * hx, cy, hz), (s * hx, cy - hy, 0), (s * hx, cy, -hz), (s * (hx + .016), cy, 0)
        for p, q in ((a, b), (b, c), (c, d), (d, a)):
            face([p, q, tip], 'jade', np.array((0, cy, 0)))
for s in (1, -1):                                                           # ochre tassel
    for dz, ln in ((-.025, .17), (0, .22), (.025, .15)):
        loft([ring(0.84, .012, 4), [(x + s * .075, y, z + dz) for x, y, z in ring(0.76, .018, 4)], [(x + s * .085, y, z + dz * 1.6) for x, y, z in ring(0.84 - ln, .003, 4)]], 'cloth')

def write():
    os.makedirs(ROOT + '/models/item', exist_ok=True); os.makedirs(ROOT + '/textures/item', exist_ok=True)
    with open(ROOT + '/models/item/mountain_guard_spear.obj', 'w') as f:
        f.write('mtllib mountain_guard_spear.mtl\no spear\n')
        for v in V: f.write('v %.5f %.5f %.5f\n' % (v[0] + .5, v[1] + .5, v[2] + .5))
        for t in VT: f.write('vt %.4f %.4f\n' % t)
        for n in N: f.write('vn %.4f %.4f %.4f\n' % tuple(n))
        f.write('usemtl spear\n')
        for _, idx in F: f.write('f ' + ' '.join('%d/%d/%d' % (i, i, i) for i in idx) + '\n')
    open(ROOT + '/models/item/mountain_guard_spear.mtl', 'w').write('newmtl spear\nKd 1 1 1\nmap_Kd stoneguard:item/mountain_guard_spear\n')
    W = H = 192
    rng = np.random.default_rng(7)
    img = np.zeros((H, W, 3))
    for i, m in enumerate(MATS):
        x = np.linspace(-1, 1, 32)[None, :]; y = np.linspace(0, 1, H)[:, None]
        sh = 1.16 - 0.30 * x ** 2 - 0.16 * y + rng.normal(0, .025, (H, 32))
        if m in ('wood', 'cloth'): sh += rng.normal(0, .09, (1, 32))
        if m == 'bronze': sh += 0.10 * (np.abs((y * 12) % 1 - .5) < .07)
        if m == 'steel': sh += 0.07 * np.sin(y * 40 + x * 5)
        if m == 'jade': sh += 0.35 * np.exp(-((x + y * 2 - 1) ** 2) * 6)
        img[:, i * 32:(i + 1) * 32] = np.array(COL[m]) * sh[..., None]
    Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(ROOT + '/textures/item/mountain_guard_spear.png')

def preview(path):
    tex = np.array(Image.open(ROOT + '/textures/item/mountain_guard_spear.png'))
    S = 3
    canvas = Image.new('RGB', (900 * S, 1100 * S), (232, 228, 220)); d = ImageDraw.Draw(canvas)
    def draw(yaw, scale, cx, cy, ymid, rot=0):
        a = np.radians(yaw); R = np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]])
        polys = []
        for mat, idx in F:
            p = np.array([R @ V[i - 1] for i in idx]); n = R @ N[idx[0] - 1]
            if n[2] <= 0: continue
            c = tex[60, MATS.index(mat) * 32 + 16] * (0.55 + 0.55 * max(0, n @ np.array([.5, .4, .77])))
            polys.append((p[:, 2].mean(), [((cx + q[0] * scale) * S, (cy - (q[1] - ymid) * scale) * S) for q in p], tuple(int(min(255, v)) for v in c)))
        for _, pts, c in sorted(polys, key=lambda t: t[0]): d.polygon(pts, fill=c)
    draw(90, 410, 130, 550, 0.35); draw(55, 410, 300, 550, 0.35); draw(78, 1150, 640, 550, 1.12)
    canvas.resize((900, 1100), Image.LANCZOS).save(path)

write()
preview('/tmp/preview_model.png')
print(len(F), 'faces')
