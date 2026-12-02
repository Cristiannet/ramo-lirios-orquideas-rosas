import math
import os
import random
import shutil
import sys
import time

FPS = 24
SPIN_SPEED = 0.6
TILT = 0.30
CAM_DIST = 4.0
GREETING = "¡Feliz cumpleaños, Val!"
MESSAGE = "para la flor más linda del mundo"
CAT = [" /\\_/\\ ", "( ^.^ )", " >   < "]
NUM_HEARTS = 18

WHITE = [244, 248, 251, 254, 255, 231]
PINK = [125, 162, 168, 205, 211, 218, 225]
RED = [52, 88, 124, 160, 196, 203]
PURPLE = [91, 92, 98, 134, 135, 141, 183]
ORCHID = [169, 175, 212, 218, 219, 225]
MAGENTA = [53, 89, 126, 163, 199, 206]
GOLD_CENTER = [94, 136, 178, 214, 220]
GREENS = [22, 28, 28, 34, 35, 71, 77, 114]
PAPER = [101, 144, 187, 223, 230, 231]
RIBBON = [88, 125, 161, 197, 204, 211]
HEART_COLORS = [161, 197, 204, 205, 211, 218]
MSG_COLORS = [161, 168, 205, 211, 218, 225, 218, 211, 205, 168]
SHADE = ".:-=+*%@"
PETAL_SHADE = "+*#%"
RESET = "\033[0m"
PIVOT_Y = 0.2

_L = (-0.45, 0.6, 0.66)
_n = math.sqrt(sum(v * v for v in _L))
LX, LY, LZ = (v / _n for v in _L)

# (tipo de flor, color, radio). El primero queda en la punta del ramo.
BOUQUET = [
    ("rose", RED, 0.145),
    ("lily", PURPLE, 0.170),
    ("orchid", ORCHID, 0.160),
    ("lily", PURPLE, 0.170),
    ("rose", PINK, 0.140),
    ("orchid", WHITE, 0.160),
    ("lily", PURPLE, 0.170),
    ("rose", RED, 0.145),
    ("orchid", ORCHID, 0.160),
]


def norm(v):
    m = math.sqrt(v[0] ** 2 + v[1] ** 2 + v[2] ** 2) or 1.0
    return (v[0] / m, v[1] / m, v[2] / m)


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def basis(axis):
    helper = (0.0, 1.0, 0.0) if abs(axis[1]) < 0.9 else (1.0, 0.0, 0.0)
    u = norm(cross(helper, axis))
    return u, cross(axis, u)


def add(p, d, k):
    return (p[0] + d[0] * k, p[1] + d[1] * k, p[2] + d[2] * k)


def build_scene():
    rnd = random.Random(21)
    pts = []
    neck = (0.0, -0.12, 0.0)

    C, D = (0.0, 0.12, 0.0), 0.68
    N = len(BOUQUET)
    golden = math.pi * (3 - math.sqrt(5))
    heads = []
    for i in range(N):
        el = math.radians(88 - 60 * math.sqrt(i / (N - 1)))
        az = i * golden
        d = (math.cos(el) * math.cos(az), math.sin(el), math.cos(el) * math.sin(az))
        pos = add(C, d, D * rnd.uniform(0.92, 1.05))
        heads.append((pos, norm(d)))

    flowers = []
    for idx, (pos, axis) in enumerate(heads):
        base = add(pos, axis, -0.03)
        for j in range(70):
            t = j / 69
            p = (base[0] + (neck[0] - base[0]) * t, base[1] + (neck[1] - base[1]) * t,
                 base[2] + (neck[2] - base[2]) * t)
            pts.append((p[0], p[1], p[2], axis[0], 0.0, axis[2], GREENS, -0.15, True, None))

        kind, pal, R = BOUQUET[idx]
        flowers.append((pos, kind, pal, R, rnd.uniform(0, 6.28)))

    for i in range(8):
        a = (i + 0.4) / 8 * 2 * math.pi
        c, s = math.cos(a), math.sin(a)
        base = (0.26 * c, 0.30, 0.26 * s)
        d = norm((c, 0.15, s))
        side = (-s, 0.0, c)
        n = norm(cross(side, d))
        L, W = 0.30, 0.07
        for ti in range(32):
            t = ti / 31
            for wi in range(-5, 6):
                w = wi / 5
                curl = 0.025 * w * w
                p = (base[0] + d[0] * L * t + side[0] * W * math.sin(math.pi * t) * w + n[0] * curl,
                     base[1] + d[1] * L * t - 0.10 * t * t + n[1] * curl,
                     base[2] + d[2] * L * t + side[2] * W * math.sin(math.pi * t) * w + n[2] * curl)
                rib = -0.25 if wi == 0 else 0.0
                pts.append((p[0], p[1], p[2], n[0], n[1], n[2], GREENS, rib, True, None))

    y0, y1, r0, r1 = -0.20, 0.30, 0.06, 0.36
    k = (r1 - r0) / (y1 - y0)
    rings = 50
    for i in range(rings):
        t = i / (rings - 1)
        r = r0 + (r1 - r0) * t
        count = max(8, int(170 * r))
        for j in range(count):
            ph = (j + rnd.random()) / count * 2 * math.pi
            c, s = math.cos(ph), math.sin(ph)
            y = y0 + (y1 - y0) * t
            if t > 0.9:
                y += 0.03 * math.sin(9 * ph)
            fold = 0.3 * (abs(math.sin(5 * ph)) - 0.6)
            nn = norm((c, -k, s))
            pts.append((r * c, y, r * s, nn[0], nn[1], nn[2], PAPER, fold, False, None))

    for i in range(7):
        a = i / 7 * 2 * math.pi
        sx, sz = 0.025 * math.cos(a), 0.025 * math.sin(a)
        for j in range(40):
            t = j / 39
            pts.append((sx * (1 + 1.2 * t), -0.20 - 0.30 * t, sz * (1 + 1.2 * t),
                        math.cos(a), 0.0, math.sin(a), GREENS, -0.1, True, None))

    by = -0.12
    br = r0 + k * (by - y0) + 0.01
    for j in range(90):
        ph = j / 90 * 2 * math.pi
        for dy in (-0.012, 0.0, 0.012):
            pts.append((br * math.cos(ph), by + dy, br * math.sin(ph),
                        math.cos(ph), 0.0, math.sin(ph), RIBBON, 0.0, False, None))
    knot = (0.0, by, br + 0.01)
    for side in (-1, 1):
        for j in range(70):
            a = j / 70 * 2 * math.pi
            lx = side * (0.07 + 0.07 * math.cos(a))
            ly = 0.04 * math.sin(a) + 0.02 * (0.07 + 0.07 * math.cos(a)) / 0.14
            for fill in (1.0, 0.7):
                pts.append((knot[0] + lx * fill, knot[1] + ly * fill, knot[2] + 0.01,
                            side * 0.3, 0.2, 0.93, RIBBON, 0.1, True, None))
        for j in range(30):
            t = j / 29
            pts.append((knot[0] + side * 0.06 * t, knot[1] - 0.15 * t, knot[2] + 0.015,
                        side * 0.2, 0.0, 0.98, RIBBON, -0.05 + 0.05 * math.sin(t * 9), True, None))
    for dx in (-0.01, 0.0, 0.01):
        pts.append((dx, by, knot[2] + 0.02, 0, 0, 1, RIBBON, 0.2, True, "@"))

    babies = []
    for _ in range(90):
        a = rnd.random() * 2 * math.pi
        el = rnd.uniform(0.3, 1.4)
        rr = rnd.uniform(0.40, 0.58)
        babies.append((rr * math.cos(a) * math.cos(el), C[1] + rr * math.sin(el),
                       rr * math.sin(a) * math.cos(el), rnd.uniform(0, 6.28)))

    sparkles = []
    for _ in range(30):
        a = rnd.random() * 2 * math.pi
        rr = rnd.uniform(0.75, 0.95)
        sparkles.append((rr * math.cos(a), rnd.uniform(-0.3, 1.0), rr * math.sin(a),
                         rnd.uniform(0, 6.28), rnd.uniform(1.5, 4.0)))

    return pts, flowers, babies, sparkles


def shade(b, pal, chars=PETAL_SHADE):
    b = min(0.999, max(0.0, b))
    return chars[int(b * len(chars))], pal[int(b * len(pal))]


def lily_cell(dx, dy, rot, pal, light):
    """Seis petalos en punta, con nervadura, pecas y estambres."""
    s = math.hypot(dx, dy)
    ph = math.atan2(-dy, dx) + rot
    step = math.pi / 3

    # estambres: filamentos claros con la punta dorada
    k = math.floor(ph / step)
    d = ph - (k + 0.5) * step
    across = abs(s * math.sin(d))
    if k % 2 == 0 and math.cos(d) > 0:
        if math.hypot(s - 0.50, across) < 0.09:
            return "@", 220, 0.07
        if s < 0.46 and across < 0.045:
            return ":", 229, 0.06
    if s < 0.13:
        return "o", 148, 0.05

    k = round(ph / step)
    d = ph - k * step
    wide = k % 2 == 0
    length, width = (1.05, 0.34) if wide else (0.95, 0.24)
    along, across = s * math.cos(d), s * math.sin(d)
    t = along / length
    if t > 1.0:
        return None
    half = width * math.sin(math.pi * max(0.0, t) ** 0.8) + 0.04
    if abs(across) > half:
        return None
    b = 0.50 + light + 0.15 * s + (0.0 if wide else -0.15)
    if abs(across) < 0.05 and t > 0.2:
        ch, color = shade(b + 0.35, pal)
        return "=", color, 0.02
    if 0.18 < s < 0.45 and math.sin(23 * dx) * math.sin(19 * dy) > 0.55:
        return "·", 225, 0.025
    ch, color = shade(b - (0.2 if abs(across) > half - 0.07 else 0.0), pal)
    return ch, color, 0.02 * (1 - s)


def orchid_cell(dx, dy, rot, pal, light):
    """Orquidea Phalaenopsis: sepalos, dos petalos anchos y labelo."""
    tilt = 0.18 * math.sin(rot)
    c, s = math.cos(tilt), math.sin(tilt)
    x, y = dx * c - dy * s, dx * s + dy * c
    ax = abs(x)

    def ellipse(cx, cy, rx, ry, turn=0.0, px=x):
        ex, ey = px - cx, y - cy
        ct, st = math.cos(turn), math.sin(turn)
        u, v = ex * ct + ey * st, -ex * st + ey * ct
        return math.hypot(u / rx, v / ry)

    # columna y labelo, por delante de todo
    if ellipse(0.0, 0.02, 0.11, 0.13) <= 1.0:
        return "@", 231, 0.08
    if ellipse(0.0, 0.22, 0.12, 0.11) <= 1.0:
        return "o", 220, 0.07
    lip = min(ellipse(0.0, 0.46, 0.19, 0.27), ellipse(0.17, 0.24, 0.13, 0.13, px=ax))
    if lip <= 1.0:
        ch, color = shade(0.65 + light - 0.2 * lip, MAGENTA)
        return ch, color, 0.06

    # petalos laterales (anchos y redondeados)
    r = ellipse(0.55, -0.14, 0.49, 0.40, -0.15, ax)
    layer = 0.03
    if r > 1.0:
        # sepalo superior y dos inferiores
        r = min(ellipse(0.0, -0.58, 0.28, 0.45), ellipse(0.38, 0.52, 0.22, 0.46, -0.6, ax))
        layer = 0.01
        if r > 1.0:
            return None
    b = 0.60 + light + 0.20 * r - (0.18 if r > 0.82 else 0.0)
    vein = abs(math.sin(7 * math.atan2(y, ax + 0.001))) < 0.22 and 0.2 < math.hypot(x, y) < 0.75
    ch, color = shade(b, pal)
    if vein:
        return ":", MAGENTA[4], layer
    return ch, color, layer


def rose_cell(dx, dy, rot, pal, light):
    """Rosa: capas de petalos enrolladas en espiral."""
    s = math.hypot(dx, dy)
    ph = math.atan2(dy, dx) + rot
    edge = 0.90 + 0.10 * abs(math.cos(2.5 * ph))
    if s > edge:
        return None
    turn = (s * 3.1 - ph / (2 * math.pi)) % 1.0
    b = 0.50 + light + 0.10 * s
    if s < 0.14:
        ch, color = shade(b - 0.1, pal)
        return "@", color, 0.07
    if turn < 0.24:
        ch, color = shade(b - 0.42, pal)
        return ":", color, 0.05 * (1 - s)
    if turn > 0.72:
        ch, color = shade(b + 0.30, pal)
        return "@" if s < 0.6 else "%", color, 0.06 * (1 - s)
    ch, color = shade(b, pal)
    return ch, color, 0.05 * (1 - s)


FLOWER_SHAPES = {"lily": lily_cell, "orchid": orchid_cell, "rose": rose_cell}


def update_hearts(hearts, dt):
    while len(hearts) < NUM_HEARTS:
        hearts.append([random.random(), 1.0 + random.random(), random.uniform(0.03, 0.08),
                       random.uniform(0, 6.28), random.choice(HEART_COLORS)])
    for h in hearts:
        h[1] -= h[2] * dt
        if h[1] < 0:
            h[0], h[1], h[4] = random.random(), 1.0, random.choice(HEART_COLORS)


def render(scene, t, cols, rows, hearts):
    pts, flowers, babies, sparkles = scene
    chars = [[" "] * cols for _ in range(rows)]
    colors = [[0] * cols for _ in range(rows)]
    zbuf = [[-1e9] * cols for _ in range(rows)]

    view_rows = rows - 5
    scale = max(1.0, min((view_rows - 2) / 1.45, (cols - 2) / 2.7))
    sx_scale = scale * 2.0
    cx = cols / 2
    cy = 1 + 0.78 * scale

    ang = t * SPIN_SPEED
    ca, sa = math.cos(ang), math.sin(ang)
    ct, st = math.cos(TILT), math.sin(TILT)

    def project(x, y, z):
        xr = x * ca - z * sa
        zr = x * sa + z * ca
        yp = y - PIVOT_Y
        yt = yp * ct - zr * st
        zt = yp * st + zr * ct
        f = CAM_DIST / (CAM_DIST - zt)
        return int(cx + xr * f * sx_scale), int(cy - yt * f * scale), zt

    def project_f(x, y, z):
        xr = x * ca - z * sa
        zr = x * sa + z * ca
        yp = y - PIVOT_Y
        yt = yp * ct - zr * st
        zt = yp * st + zr * ct
        f = CAM_DIST / (CAM_DIST - zt)
        return cx + xr * f * sx_scale, cy - yt * f * scale, zt, f

    def plot(col, row, z, ch, color):
        if 0 <= row < view_rows and 0 <= col < cols and z > zbuf[row][col]:
            zbuf[row][col] = z
            chars[row][col] = ch
            colors[row][col] = color

    for x, y, _, phase, color in hearts:
        col = int((x + 0.015 * math.sin(t * 1.2 + phase)) * cols) % cols
        plot(col, int(y * view_rows), -50, "♥", color)

    for x, y, z, nx, ny, nz, pal, tone, two_sided, override in pts:
        col, row, zt = project(x, y, z)
        nxr = nx * ca - nz * sa
        nzr = nx * sa + nz * ca
        nyt = ny * ct - nzr * st
        nzt = ny * st + nzr * ct
        dot = nxr * LX + nyt * LY + nzt * LZ
        if two_sided and dot < 0:
            dot = -dot * 0.55
        b = 0.25 + 0.75 * max(0.0, dot) + tone
        b = min(0.999, max(0.0, b))
        if override == "P":
            ch = PETAL_SHADE[int(b * len(PETAL_SHADE))]
        else:
            ch = override or SHADE[int(b * len(SHADE))]
        plot(col, row, zt, ch, pal[int(b * len(pal))])

    for (x, y, z), kind, pal, R, seed in flowers:
        fx, fy, zt, f = project_f(x, y, z)
        rx, ry = R * f * sx_scale, R * f * scale
        dim = -0.4 * (1 - min(1.0, max(0.0, (zt + 0.6) / 1.2)))
        rot = seed + ang * 0.7
        cell = FLOWER_SHAPES[kind]
        for row in range(int(fy - 1.15 * ry) - 1, int(fy + 1.15 * ry) + 2):
            dy = (row + 0.5 - fy) / ry
            for col in range(int(fx - 1.15 * rx) - 1, int(fx + 1.15 * rx) + 2):
                dx = (col + 0.5 - fx) / rx
                hit = cell(dx, dy, rot, pal, 0.10 + 0.5 * dim - 0.10 * dx - 0.14 * dy)
                if hit:
                    ch, color, depth = hit
                    plot(col, row, zt + depth, ch, color)
                elif cell(dx * 0.86, dy * 0.86, rot, pal, 0.0):
                    plot(col, row, zt - 0.01, " ", 0)

    for x, y, z, phase in babies:
        col, row, zt = project(x, y, z)
        star = math.sin(t * 2 + phase) > 0.6
        plot(col, row, zt + 0.02, "*" if star else "·", 231 if star else 255)

    for x, y, z, phase, speed in sparkles:
        col, row, zt = project(x, y, z)
        tw = math.sin(t * speed + phase)
        if tw > 0.85:
            plot(col, row, zt, "*", 231)
        elif tw > 0.4:
            plot(col, row, zt, "+", 225)
        elif tw > 0.0:
            plot(col, row, zt, "·", 218)

    def text(line, row, color_at):
        start = max(0, (cols - len(line)) // 2)
        for i, ch in enumerate(line):
            if start + i < cols:
                chars[row][start + i] = ch
                colors[row][start + i] = color_at(i)

    for i, line in enumerate(CAT):
        text(line, view_rows + i, lambda _: 218)
    shift = int(t * 6)
    text(GREETING, rows - 2, lambda i: MSG_COLORS[(i + shift) % len(MSG_COLORS)])
    text(MESSAGE, rows - 1, lambda i: MSG_COLORS[(i + shift) % len(MSG_COLORS)])

    lines = []
    for r in range(rows):
        rc, rcol = chars[r], colors[r]
        last = -1
        parts = []
        for c in range(cols):
            ch = rc[c]
            if ch != " " and rcol[c] != last:
                last = rcol[c]
                parts.append(f"\033[38;5;{last}m")
            parts.append(ch)
        lines.append("".join(parts))
    return "\033[H" + "\n".join(lines) + RESET


def main():
    if os.name == "nt":
        os.system("")
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

    scene = build_scene()
    hearts = []
    sys.stdout.write("\033[?25l\033[2J")
    start = last = time.perf_counter()
    last_size = None
    try:
        while True:
            now = time.perf_counter()
            dt, last = now - last, now
            size = shutil.get_terminal_size((80, 30))
            cols, rows = max(20, size.columns - 1), max(12, size.lines - 1)
            if (cols, rows) != last_size:
                sys.stdout.write("\033[2J")
                last_size = (cols, rows)
            update_hearts(hearts, dt)
            sys.stdout.write(render(scene, now - start, cols, rows, hearts))
            sys.stdout.flush()
            wait = 1 / FPS - (time.perf_counter() - now)
            if wait > 0:
                time.sleep(wait)
    except KeyboardInterrupt:
        pass
    finally:
        sys.stdout.write(RESET + "\033[?25h\033[2J\033[H")
        print("\033[38;5;205m♥\033[0m")


main()
