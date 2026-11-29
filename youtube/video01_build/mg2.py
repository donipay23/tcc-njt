"""Motion graphics for part two (chapters 7b-11) + extra overlays."""
from mg import *

UKC, FRC = '#C8102E', '#0055A4'

def list_overlay(items):
    """items: [(text, local_t)] kinetic checklist on the left over footage."""
    def f(cv, t, d):
        a0 = fade_env(t, d, 0.3, 0.5)
        sh = skia.GradientShader.MakeLinear([(0, 0), (W * 0.55, 0)], [C('#000000', int(170 * a0)), C('#000000', 0)])
        cv.drawPaint(skia.Paint(Shader=sh))
        for i, (s, ts) in enumerate(items):
            k = ease_out(prog(t, ts, ts + 0.35))
            if k <= 0: continue
            y = 300 + i * 105
            a = int(255 * k * a0)
            cv.drawRect(skia.Rect.MakeXYWH(110, y - 40, 8, 46), P(ORANGE, a))
            draw_text(cv, s, 140 + (1 - k) * 30, y, font('bebas', 64), WHITE, a, tracking=4)
    return f

def word_caption(word, t_in=0.05, color=WHITE):
    def f(cv, t, d):
        a = fade_env(t - t_in, d - t_in, 0.12, 0.15) if t > t_in else 0
        if a <= 0: return
        cv.drawPaint(P('#000000', int(90 * a)))
        sc = lerp(1.15, 1.0, ease_out(prog(t, t_in, t_in + 0.4)))
        cv.save(); cv.translate(W / 2, H / 2 + 60); cv.scale(sc, sc)
        draw_text(cv, word, 0, 0, font('bebas', 230), color, int(255 * a), align='center', tracking=24, glow='#000000')
        cv.restore()
    return f

def big_statement(lines, t_in=0.3, dark=0.45):
    def f(cv, t, d):
        cv.drawPaint(P('#000000', int(255 * dark * clamp(t / 0.6))))
        for i, (s, ts, size, col) in enumerate(lines):
            k = ease_out(prog(t, t_in + ts, t_in + ts + 0.6))
            a = int(255 * k * fade_env(t, d, 0.3, 0.5))
            draw_text(cv, s, W / 2, H / 2 - 40 + i * (size + 10) - (len(lines) - 1) * 40 + (1 - k) * 20,
                      font('bebas', size) if size > 40 else font('monob', size), col, a, align='center', tracking=6 if size > 40 else 6)
    return f

# ---------------------------------------------------------------- errors fan
def mg_error(cv, t, d):
    blueprint_bg(cv, t)
    x0, y0, x1 = 200, H / 2 + 40, W - 200
    k = ease_io(prog(t, 0.0, 1.0))
    cv.drawLine(x0, y0, lerp(x0, x1, k), y0, P(WHITE, 220, stroke=4))
    draw_text(cv, 'PLANNED ROUTE', x0, y0 - 24, font('monob', 22), WHITE, int(255 * k), tracking=4)
    ka = ease_io(prog(t, 1.2, d - 0.6))
    ang = math.radians(7.0 * ka)  # exaggerated for clarity
    xe = lerp(x0, x1, ka); ye = y0 + (xe - x0) * math.tan(ang)
    cv.drawLine(x0, y0, xe, ye, P(RED, 255, stroke=5))
    cv.drawLine(x0, y0, xe, ye, P(RED, 90, stroke=16, blur=8))
    if ka > 0.05:
        draw_text(cv, 'A FRACTION OF A DEGREE', x0 + 40, y0 + 90, font('monob', 26), RED, int(255 * clamp(ka * 4)), tracking=3)
        cv.drawLine(xe, y0, xe, ye, P(ORANGE, 255, stroke=4))
        cv.drawLine(xe - 16, y0, xe + 16, y0, P(ORANGE, 255, stroke=4)); cv.drawLine(xe - 16, ye, xe + 16, ye, P(ORANGE, 255, stroke=4))
        draw_text(cv, 'MANY METRES APART', xe - 30, (y0 + ye) / 2 + 30, font('bebas', 80), ORANGE, int(255 * clamp(ka * 2 - 0.6)), align='right', tracking=3)
    draw_text(cv, 'NOT TO SCALE', W - 200, H - 60, font('mono', 18), GREY, 200, align='right', tracking=3)
    a = int(255 * clamp((t - 0.3) / 0.5))
    draw_text(cv, 'TINY ERRORS ADD UP', W / 2, 200, font('bebas', 110), WHITE, a, align='center', tracking=8)
    vignette(cv, 0.45)

# ---------------------------------------------------------------- probe hole / breakthrough
def chalk_wall(cv, t, seed=4):
    cv.clear(C('#16130E'))
    rng = random.Random(seed)
    for i in range(170):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        cv.drawCircle(x, y, rng.uniform(30, 160), P(rng.choice(['#3B3528', '#4A4333', '#2C271D']), rng.randint(40, 110), blur=36))
    for i in range(40):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        cv.drawLine(x, y, x + rng.uniform(-60, 60), y + rng.uniform(10, 70), P('#0E0C08', 120, stroke=3))
    cv.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeRadial((W / 2, H / 2), W * 0.6, [C('#E8C98A', 40), C('#000000', 0)], [0, 1])))

def mg_probe(cv, t, d):
    chalk_wall(cv, t)
    # drill bit poking through the centre with crumbs
    k = ease_out(prog(t, 0.6, d - 0.3))
    cx, cy = W / 2, H / 2
    r = lerp(4, 34, k)
    cv.drawCircle(cx, cy, r + 30, P('#000000', 200, blur=20))
    cv.drawCircle(cx, cy, r, P('#FFF4DC', int(255 * k), blur=4))
    rng = random.Random(int(t * 12))
    for i in range(int(30 * k)):
        a = rng.uniform(0, 2 * math.pi); dist = rng.uniform(r, r + 120)
        cv.drawCircle(cx + math.cos(a) * dist, cy + math.sin(a) * dist + (t * 60 % 40), rng.uniform(2, 6), P('#B8A880', 200))
    a = int(255 * clamp((t - 0.3) / 0.4))
    draw_text(cv, 'PROBE HOLE', 120, 170, font('bebas', 96), ORANGE, a, tracking=8)
    draw_text(cv, 'THE LAST FEW METRES OF CHALK', 124, 214, font('monob', 24), WHITE, a, tracking=4)
    vignette(cv, 0.6)

def mg_breakthrough(cv, t, d):
    chalk_wall(cv, t, 7)
    s = '1 DECEMBER 1990'
    a = int(255 * clamp(t / 0.4))
    draw_text(cv, s, W / 2, 200, font('bebas', 120), WHITE, a, align='center', tracking=12, glow='#000000')
    k = ease_in(prog(t, 1.6, d))
    cx, cy = W / 2, H / 2 + 80
    if k > 0:
        rng = random.Random(3)
        for i in range(14):
            ang = i / 14 * 2 * math.pi
            L = 600 * k * rng.uniform(0.6, 1.2)
            pts = [(cx, cy)]
            for j in range(1, 6):
                pts.append((cx + math.cos(ang + rng.uniform(-0.2, 0.2)) * L * j / 5, cy + math.sin(ang + rng.uniform(-0.2, 0.2)) * L * j / 5))
            cv.drawPath(poly(pts), P('#FFE7B0', int(200 * k), stroke=3, blur=2))
        cv.drawCircle(cx, cy, 300 * k, P('#FFF1D0', int(150 * k), blur=60))
        cv.drawCircle(cx, cy, 90 * k + 4, P('#FFFFFF', 255, blur=14))
    vignette(cv, 0.55)

def mg_names(t_cozette):
    def f(cv, t, d):
        blueprint_bg(cv, t, 0.5)
        for side, (name, country, col, ts) in enumerate((('GRAHAM FAGG', 'ENGLAND', UKC, 1.3), ('PHILIPPE COZETTE', 'FRANCE', FRC, t_cozette))):
            k = ease_out(prog(t, ts, ts + 0.6))
            cx = W * (0.27 if side == 0 else 0.73)
            # silhouette
            a = int(255 * k)
            hx, hy = cx + (1 - k) * (-80 if side == 0 else 80), 470
            cv.drawCircle(hx, hy - 120, 70, P('#24364F', a)); cv.drawCircle(hx, hy - 120, 70, P(WHITE, a // 2, stroke=2))
            cv.drawPath(poly([(hx - 150, hy + 170), (hx - 130, hy - 20), (hx, hy - 50), (hx + 130, hy - 20), (hx + 150, hy + 170)], True), P('#24364F', a))
            # hard hat
            cv.drawPath(poly([(hx - 78, hy - 140), (hx - 60, hy - 200), (hx + 60, hy - 200), (hx + 78, hy - 140)], True), P('#F5B700', a))
            cv.drawRect(skia.Rect.MakeXYWH(hx - 190, 740, 380, 6), P(col, a))
            draw_text(cv, name, hx, 820, font('bebas', 84), WHITE, a, align='center', tracking=4)
            draw_text(cv, country, hx, 866, font('monob', 26), GREY, a, align='center', tracking=8)
        k0 = ease_out(prog(t, 0.0, 0.5))
        draw_text(cv, 'TWO CONSTRUCTION WORKERS', W / 2, 150, font('monob', 30), ORANGE, int(255 * k0), align='center', tracking=8)
        cv.drawLine(W / 2, 220, W / 2, 900, P(WHITE, int(90 * k0), stroke=2))
        vignette(cv, 0.45)
    return f

def mg_iceage(cv, t, d):
    cam = map_base(cv, t, d, 1.1, 1.25, (1.4, 51.0))
    k = ease_io(prog(t, 1.0, 3.2))
    # ancient land bridge (stylised) between the two coasts
    if k > 0:
        pts = [cam.to_screen(*ll) for ll in ((0.9, 51.35), (1.4, 51.3), (2.0, 51.15), (2.5, 51.05), (2.0, 50.75), (1.6, 50.85), (1.2, 50.95), (0.8, 51.05))]
        p = poly(pts, True)
        cv.drawPath(p, P('#3E5C3A', int(210 * k)))
        cv.drawPath(p, P('#7FB069', int(255 * k), stroke=3))
        draw_text(cv, 'ICE AGE LAND BRIDGE', W / 2, 140, font('bebas', 90), '#9ED38A', int(255 * k * (1 - prog(t, 5.2, 5.8))), align='center', tracking=6)
    kf = ease_io(prog(t, 5.0, 6.0))
    if kf > 0:
        cv.drawPaint(P(NAVY, int(0 * kf)))
        dx, dy = cam.to_screen(*FOLK); cx, cy = cam.to_screen(*COQ)
        kk = ease_io(prog(t, 5.6, 7.4))
        cv.drawLine(dx, dy, lerp(dx, cx, kk), lerp(dy, cy, kk), P(ORANGE, 255, stroke=7))
        cv.drawLine(dx, dy, lerp(dx, cx, kk), lerp(dy, cy, kk), P(ORANGE, 120, stroke=20, blur=10))
        draw_text(cv, 'CONNECTED AGAIN · 1990', W / 2, 140, font('bebas', 90), ORANGE, int(255 * kf), align='center', tracking=6)
    a = int(255 * clamp(t / 0.5))
    draw_text(cv, 'BRITAIN', *[v for v in cam.to_screen(0.2, 51.45)], font('bebas', 56), WHITE, a, align='center', tracking=8)
    draw_text(cv, 'EUROPE', *[v for v in cam.to_screen(2.6, 50.6)], font('bebas', 56), WHITE, a, align='center', tracking=8)
    vignette(cv, 0.5)

def mg_accuracy(cv, t, d):
    blueprint_bg(cv, t)
    k = ease_out(prog(t, 0.2, 1.0))
    draw_text(cv, 'THE ACCURACY?', W / 2, 190, font('bebas', 100), WHITE, int(255 * k), align='center', tracking=8)
    # two tunnel bores overlapping almost perfectly
    cx, cy, r = W / 2, H / 2 + 70, 230
    ka = ease_io(prog(t, 2.0, 5.5))
    off = lerp(380, 26, ka)
    cv.drawCircle(cx - off / 2, cy, r, P(UKC, 200, stroke=8))
    cv.drawCircle(cx + off / 2, cy - off * 0.15, r, P(FRC, 230, stroke=8))
    draw_text(cv, 'UK BORE', cx - off / 2 - r - 30, cy - r, font('monob', 22), '#FF8A8A', 255, align='right', tracking=3)
    draw_text(cv, 'FRENCH BORE', cx + off / 2 + r + 30, cy - r, font('monob', 22), '#8AB8FF', 255, tracking=3)
    kb = ease_out(prog(t, 5.6, 6.3))
    if kb > 0:
        cv.drawRoundRect(skia.Rect.MakeXYWH(cx - 260, cy + r + 40, 520, 120), 10, 10, P('#000000', int(150 * kb)))
        draw_text(cv, '< 0.5 M', cx, cy + r + 135, font('bebas', 120), ORANGE, int(255 * kb), align='center', tracking=4, glow=ORANGE)
    vignette(cv, 0.45)

# ---------------------------------------------------------------- buried TBMs
def mg_buried(cv, t, d):
    xsection(cv, t, labels=False, layers_k=1.0)
    L0 = 260
    xend = 1380
    pts = tunnel_path(L0, xend)
    cv.drawPath(poly(pts), P('#000000', 160, stroke=26)); cv.drawPath(poly(pts), P('#3A3A3A', 255, stroke=18))
    ex, ey = pts[-1]
    k = ease_io(prog(t, 0.8, 5.5))
    # side branch turning down into the clay
    branch = [(ex, ey)] + [(ex + 30 * math.sin(i / 10 * 1.3) * 3 + i * 8, ey + i * i * 1.1) for i in range(1, 15)]
    seg = branch[:max(2, int(len(branch) * k))]
    cv.drawPath(poly(seg), P('#000000', 160, stroke=26)); cv.drawPath(poly(seg), P('#3A3A3A', 255, stroke=18))
    tx, ty = seg[-1]
    if len(seg) > 1:
        ang = math.degrees(math.atan2(seg[-1][1] - seg[-2][1], seg[-1][0] - seg[-2][0]))
    else: ang = 0
    cv.save(); cv.translate(tx, ty); cv.rotate(ang)
    tbm_icon(cv, 0, 0, 1, t * (1 - prog(t, 5.5, 6.5)), int(255 * (1 - 0.5 * prog(t, 9, 11))), 0.9)
    cv.restore()
    # main tunnel continues (rail tunnel) with a train passing
    pts2 = tunnel_path(L0, W - 230, dy=-26)
    cv.drawPath(poly(pts2), P(ORANGE, 255, stroke=8))
    ph = (t * 0.12) % 1
    i = int(ph * (len(pts2) - 1))
    if prog(t, 9.0, 9.4) > 0:
        tx2, ty2 = pts2[i]
        cv.drawRoundRect(skia.Rect.MakeXYWH(tx2 - 60, ty2 - 12, 120, 24), 8, 8, P(WHITE, int(255 * prog(t, 9.0, 9.4))))
    a = int(255 * clamp((t - 5.0) / 0.6))
    draw_text(cv, 'LEFT IN THE ROCK', W / 2, 220, font('bebas', 110), ORANGE, a, align='center', tracking=8)
    a2 = int(255 * clamp((t - 11.4) / 0.6))
    vignette(cv, 0.45)

def mg_samphire(cv, t, d):
    blueprint_bg(cv, t, 0.6)
    sea_y = 700
    cv.drawRect(skia.Rect.MakeLTRB(0, sea_y, W, H), P('#123A5C'))
    pts = [(x, sea_y + 6 * math.sin(x / 50 + t * 2)) for x in range(0, W + 10, 12)]
    cv.drawPath(poly(pts), P(BLUE, 255, stroke=3))
    # white cliff
    cliff = [(0, 180), (620, 180), (660, 300), (700, sea_y + 40), (0, sea_y + 40)]
    cv.drawPath(poly(cliff, True), P('#ECE6D4'))
    cv.drawLine(0, 180, 620, 180, P('#4E7A3A', 255, stroke=12))
    # spoil platform growing seaward
    k = ease_io(prog(t, 0.4, d - 1.0))
    xr = lerp(700, 1500, k)
    land = [(660, sea_y - 60), (xr, sea_y - 60), (xr + 60, sea_y + 30), (690, sea_y + 30)]
    cv.drawPath(poly(land, True), P('#CFC7AE'))
    cv.drawLine(660, sea_y - 60, xr, sea_y - 60, P('#5E8C45', 255, stroke=10))
    # conveyor dropping chalk
    for i in range(14):
        ph = (t * 1.4 + i / 14) % 1
        x = lerp(560, xr - 30, ph); y = sea_y - 160 + 90 * ph * ph
        cv.drawCircle(x, y, 7, P(CHALK, 230))
    cv.drawLine(560, sea_y - 170, 900, sea_y - 170, P(GREY, 220, stroke=6))
    a = int(255 * clamp((t - 0.5) / 0.5))
    draw_text(cv, 'BRAND-NEW LAND', 1180, 300, font('bebas', 110), ORANGE, a, align='center', tracking=6)
    draw_text(cv, 'BUILT FROM TUNNEL CHALK', 1180, 350, font('monob', 26), WHITE, a, align='center', tracking=5)
    draw_text(cv, 'SHAKESPEARE CLIFF', 300, 150, font('monob', 22), GREY, a, align='center', tracking=4)
    vignette(cv, 0.45)

# ---------------------------------------------------------------- systems
def tunnel_long(cv, y, h, col='#1B2738'):
    cv.drawRoundRect(skia.Rect.MakeXYWH(120, y, W - 240, h), h / 2, h / 2, P(col))
    cv.drawRoundRect(skia.Rect.MakeXYWH(120, y, W - 240, h), h / 2, h / 2, P(WHITE, 150, stroke=3))

def train_shape(cv, x, y, w=420, h=70, col=WHITE, a=255):
    cv.drawRoundRect(skia.Rect.MakeXYWH(x, y, w, h), 30, 30, P(col, a))
    for i in range(6):
        cv.drawRect(skia.Rect.MakeXYWH(x + 30 + i * 62, y + 14, 40, 18), P('#1B2738', a))

def mg_heat(t_cool):
    def f(cv, t, d):
        blueprint_bg(cv, t)
        y, h = 430, 200
        heat = ease_io(prog(t, 0.6, t_cool))
        cool = ease_io(prog(t, t_cool, t_cool + 3.0))
        level = heat * (1 - 0.75 * cool)
        tunnel_long(cv, y, h, '#1B2738')
        cv.drawRoundRect(skia.Rect.MakeXYWH(120, y, W - 240, h), h / 2, h / 2, P('#E5484D', int(150 * level)))
        for i in range(3):
            x = ((t * 900 + i * 700) % (W + 600)) - 500
            train_shape(cv, x, y + 70, 420, 70)
        # heat waves
        for i in range(10):
            x = 260 + i * 150
            ph = (t * 0.8 + i * 0.13) % 1
            cv.drawPath(poly([(x + 12 * math.sin(ph * 6 + j), y - 20 - j * 8 - 60 * ph) for j in range(8)]), P('#FF7A4A', int(200 * level * (1 - ph)), stroke=3))
        # thermometer
        tx, ty = 1650, 130
        cv.drawRoundRect(skia.Rect.MakeXYWH(tx, ty, 40, 220), 20, 20, P(WHITE, 200, stroke=3))
        hh = 200 * (0.2 + 0.8 * level)
        cv.drawRoundRect(skia.Rect.MakeXYWH(tx + 8, ty + 212 - hh, 24, hh), 12, 12, P('#E5484D' if level > 0.4 else BLUE))
        draw_text(cv, 'TEMPERATURE', tx + 20, ty + 270, font('monob', 20), WHITE, 255, align='center', tracking=3)
        # chilled pipes
        if cool > 0:
            for yy in (y + h + 40, y - 40):
                cv.drawLine(120, yy, lerp(120, W - 120, cool), yy, P(BLUE, 255, stroke=12))
                for i in range(12):
                    ph = (t * 0.5 + i / 12) % 1
                    x = lerp(120, W - 120, ph)
                    if x < lerp(120, W - 120, cool): cv.drawCircle(x, yy, 7, P('#CDEBFF', 230))
            draw_text(cv, 'CHILLED WATER PIPES', W / 2, y + h + 120, font('bebas', 80), BLUE, int(255 * cool), align='center', tracking=6)
        a = int(255 * clamp((t - 0.3) / 0.5)) if cool < 0.5 else int(255 * (1 - cool))
        draw_text(cv, 'TRAINS = HEAT', W / 2, 250, font('bebas', 110), '#FF8A5A', a, align='center', tracking=8)
        vignette(cv, 0.45)
    return f

def mg_piston(t_ducts):
    def f(cv, t, d):
        blueprint_bg(cv, t)
        y1, y2, h = 330, 640, 160
        tunnel_long(cv, y1, h); tunnel_long(cv, y2, h)
        duct = ease_out(prog(t, t_ducts, t_ducts + 1.0))
        px = lerp(-450, W - 700, ease_io(prog(t, 0.4, d - 0.5))) if t_ducts > 50 else lerp(500, W - 700, ease_io(prog(t, 0, d)))
        train_shape(cv, px, y1 + 45, 450, 70, ORANGE)
        # pressure wall in front of the train
        front = px + 470
        dens = 0.25 + 0.75 * (1 - duct * 0.7)
        for i in range(22):
            for j in range(4):
                xx = front + i * 22 + (math.sin(t * 9 + i + j) * 4)
                yy = y1 + 30 + j * 33
                a = int(255 * dens * clamp(1 - i / 22))
                cv.drawCircle(xx, yy, 5, P(WHITE, a))
        if duct < 0.2:
            draw_text(cv, 'PISTON EFFECT', W / 2, 220, font('bebas', 110), WHITE, int(255 * clamp((t - 0.3) / 0.5)), align='center', tracking=8)
        # pressure meter
        mx, my = 1650, 900
        val = clamp(prog(t, 0.5, 4.0) * (1 - 0.65 * duct))
        cv.drawArc(skia.Rect.MakeXYWH(mx - 90, my - 90, 180, 180), 180, 180, False, P(WHITE, 160, stroke=6))
        ang = math.radians(180 + 180 * val)
        cv.drawLine(mx, my, mx + math.cos(ang) * 80, my + math.sin(ang) * 80, P(RED if val > 0.6 else '#2FA36B', 255, stroke=6))
        draw_text(cv, 'AIR PRESSURE', mx, my + 50, font('monob', 20), WHITE, 255, align='center', tracking=3)
        if duct > 0:
            for i, x in enumerate(range(400, W - 300, 300)):
                kk = clamp(duct * 3 - i * 0.3)
                cv.drawRect(skia.Rect.MakeLTRB(x, y1 + h, x + 40, lerp(y1 + h, y2, kk)), P(BLUE, 230))
                ph = (t * 1.2 + i * 0.2) % 1
                if kk >= 1: cv.drawCircle(x + 20, lerp(y1 + h, y2, ph), 8, P('#CDEBFF', 230))
            draw_text(cv, 'PRESSURE-RELIEF DUCTS', W / 2, 220, font('bebas', 100), BLUE, int(255 * duct), align='center', tracking=6)
        draw_text(cv, 'RAIL TUNNEL', 140, y1 - 16, font('monob', 20), GREY, 255, tracking=4)
        draw_text(cv, 'RAIL TUNNEL', 140, y2 - 16, font('monob', 20), GREY, 255, tracking=4)
        vignette(cv, 0.45)
    return f

def mg_pressure(t_smoke):
    def f(cv, t, d):
        blueprint_bg(cv, t)
        specs = [(560, 560, 200, 'RAIL'), (1360, 560, 200, 'RAIL'), (960, 600, 120, 'SERVICE')]
        for cx, cy, r, lab in specs:
            cv.drawCircle(cx, cy, r + 14, P('#2A2A2A')); cv.drawCircle(cx, cy, r, P('#1A2638'))
            cv.drawCircle(cx, cy, r + 14, P(WHITE, 200, stroke=3))
            draw_text(cv, lab + ' TUNNEL', cx, cy - r - 40, font('bebas', 48), ORANGE if lab == 'SERVICE' else WHITE, 255, align='center', tracking=4)
        k = ease_out(prog(t, 0.3, 1.2))
        cv.drawCircle(960, 600, 120, P('#2FA36B', int(90 * k)))
        draw_text(cv, 'HIGHER', 960, 600, font('bebas', 56), '#7CD6A6', int(255 * k), align='center', tracking=4)
        draw_text(cv, 'PRESSURE', 960, 650, font('bebas', 44), '#7CD6A6', int(255 * k), align='center', tracking=4)
        # airflow arrows outward
        for side in (-1, 1):
            for j in range(3):
                ph = (t * 0.9 + j / 3) % 1
                x = 960 + side * lerp(130, 240, ph); y = 600 + (j - 1) * 40
                cv.drawPath(poly([(x - side * 16, y - 12), (x, y), (x - side * 16, y + 12)]), P('#7CD6A6', int(255 * k * (1 - ph)), stroke=5))
        ks = ease_io(prog(t, t_smoke, t_smoke + 1.5))
        if ks > 0:
            rng = random.Random(2)
            for i in range(40):
                ph = (t * 0.3 + rng.random()) % 1
                x = 1360 + rng.uniform(-150, 150); y = 560 + rng.uniform(-150, 150)
                x = min(x, 1360 + 180) - 40 * ph * 0
                cv.drawCircle(x - 120 * ph * 0.2, y - 40 * ph, 22 + 20 * ph, P('#6B6B6B', int(110 * ks * (1 - ph * 0.5)), blur=10))
            draw_text(cv, 'SMOKE STAYS OUT OF THE ESCAPE ROUTE', W / 2, 950, font('bebas', 64), WHITE, int(255 * ks), align='center', tracking=4)
        vignette(cv, 0.45)
    return f

# ---------------------------------------------------------------- opening / numbers
def mg_opening_map(t_pres, t_meet):
    def f(cv, t, d):
        cam = map_base(cv, t, d, 1.2, 1.35, (1.5, 51.03))
        fx, fy = cam.to_screen(*FOLK); cx, cy = cam.to_screen(*COQ)
        cv.drawLine(fx, fy, cx, cy, P(GREY, 200, stroke=4))
        a = int(255 * clamp(t / 0.5))
        draw_text(cv, '6 MAY 1994', 120, 170, font('bebas', 110), ORANGE, a, tracking=6)
        draw_text(cv, 'OPENING DAY', 124, 214, font('monob', 26), WHITE, a, tracking=6)
        kq = ease_io(prog(t, 0.6, 3.0))
        qx, qy = lerp(fx, cx, kq), lerp(fy, cy, kq)
        cv.drawCircle(qx, qy, 14, P(UKC)); cv.drawCircle(qx, qy, 14, P(WHITE, 255, stroke=3))
        draw_text(cv, 'THE QUEEN', qx - 24, qy - 34, font('monob', 24), WHITE, int(255 * clamp(kq * 4) * (1 - prog(t, t_pres, t_pres + 0.5))), align='right', tracking=3)
        kp = ease_io(prog(t, t_pres, t_pres + 2.0))
        if kp > 0:
            px, py = lerp(cx, fx, kp), lerp(cy, fy, kp)
            cv.drawCircle(px, py, 14, P(FRC)); cv.drawCircle(px, py, 14, P(WHITE, 255, stroke=3))
            draw_text(cv, 'THE PRESIDENT', px + 24, py + 50, font('monob', 24), WHITE, int(255 * clamp(kp * 4)), tracking=3)
        km = ease_out(prog(t, t_meet, t_meet + 0.6))
        if km > 0:
            pr = (t * 0.8) % 1
            cv.drawCircle(cx, cy, 20 + 60 * pr, P(ORANGE, int(220 * (1 - pr) * km), stroke=4))
            marker(cv, cx, cy, 'CEREMONY AT CALAIS', int(255 * km))
        vignette(cv, 0.5)
    return f

def mg_numbers(t_38):
    def f(cv, t, d):
        blueprint_bg(cv, t)
        x0, x1, y = 200, W - 200, 560
        k = ease_io(prog(t, 0.4, 2.0))
        cv.drawRoundRect(skia.Rect.MakeXYWH(x0, y, (x1 - x0) * k, 70), 12, 12, P(GREY, 220))
        km = 50 * k
        draw_text(cv, f'{km:.0f} KM', x0, y - 40, font('bebas', 140), WHITE, int(255 * clamp(k * 3)), tracking=4)
        draw_text(cv, 'TOTAL LENGTH', x0 + 4, y - 190 + 30, font('monob', 24), GREY, int(255 * clamp(k * 3)), tracking=5)
        # undersea section (approx 37.9 of 50.45 km)
        k2 = ease_io(prog(t, t_38, t_38 + 1.8))
        if k2 > 0:
            s0 = x0 + (x1 - x0) * 0.13
            w = (x1 - x0) * 0.75 * k2
            cv.drawRoundRect(skia.Rect.MakeXYWH(s0, y, w, 70), 6, 6, P(BLUE, 255))
            for i in range(int(w / 60)):
                xx = s0 + i * 60 + 20
                cv.drawPath(poly([(xx, y - 18), (xx + 15, y - 28), (xx + 30, y - 18)]), P(BLUE, 200, stroke=3))
            draw_text(cv, f'{38 * k2:.0f} KM UNDER THE SEA', s0 + w / 2, y + 160, font('bebas', 96), BLUE, int(255 * clamp(k2 * 3)), align='center', tracking=4)
            k3 = ease_out(prog(t, t_38 + 3.2, t_38 + 3.8))
            draw_text(cv, 'THE LONGEST UNDERSEA TUNNEL SECTION IN THE WORLD', W / 2, y + 240, font('monob', 28), ORANGE, int(255 * k3), align='center', tracking=4)
        vignette(cv, 0.45)
    return f

def mg_cost(cv, t, d):
    blueprint_bg(cv, t)
    base = 830
    k1 = ease_out(prog(t, 0.3, 1.0))
    draw_text(cv, 'THE FINAL PRICE', W / 2, 200, font('bebas', 110), WHITE, int(255 * k1), align='center', tracking=8)
    bw = 300
    h1 = 230 * k1
    cv.drawRect(skia.Rect.MakeLTRB(560, base - h1, 560 + bw, base), P(BLUE))
    draw_text(cv, 'ORIGINAL BUDGET', 560 + bw / 2, base + 50, font('monob', 24), WHITE, int(255 * k1), align='center', tracking=3)
    k2 = ease_io(prog(t, 2.0, 4.5))
    h2 = 230 * k1 + 230 * k2
    cv.drawRect(skia.Rect.MakeLTRB(1060, base - h2, 1060 + bw, base), P(RED, int(255 * k1)))
    draw_text(cv, 'FINAL COST', 1060 + bw / 2, base + 50, font('monob', 24), WHITE, int(255 * k1), align='center', tracking=3)
    if k2 > 0.1:
        draw_text(cv, f'≈ {1 + k2:.1f}×', 1060 + bw / 2, base - h2 - 30, font('bebas', 120), RED, int(255 * clamp(k2 * 2)), align='center', tracking=3)
    cv.drawLine(460, base, 1460, base, P(WHITE, 200, stroke=3))
    vignette(cv, 0.45)

def mg_quote(cv, t, d):
    cv.clear(C('#050608'))
    k1 = ease_out(prog(t, 0.1, 0.8))
    draw_text(cv, 'THEY ARE ONLY IMPOSSIBLE…', W / 2, H / 2 - 20, font('bebas', 120), WHITE, int(255 * k1), align='center', tracking=10)
    k2 = ease_out(prog(t, 1.75, 2.4))
    draw_text(cv, 'UNTIL SOMEONE FINISHES THEM.', W / 2, H / 2 + 120, font('bebas', 120), ORANGE, int(255 * k2), align='center', tracking=10, glow=ORANGE)
    vignette(cv, 0.6)

def mg_teaser(t_built, t_sink):
    def f(cv, t, d):
        blueprint_bg(cv, t, 0.6)
        sea = 640
        sink = ease_io(prog(t, t_sink, d)) * 22
        # island
        k = ease_out(prog(t, t_built, t_built + 1.2))
        isl = [(520, sea + 40 + sink), (600, sea - 70 * k + sink), (1320, sea - 70 * k + sink), (1400, sea + 40 + sink)]
        cv.drawPath(poly(isl, True), P('#5B6B7A', int(255 * k)))
        # runway
        cv.drawRect(skia.Rect.MakeLTRB(640, sea - 70 * k - 6 + sink, 1280, sea - 70 * k + 4 + sink), P(WHITE, int(220 * k)))
        # plane
        if k >= 1:
            px = 640 + ((t - t_built) * 120) % 640
            cv.drawPath(poly([(px, sea - 92 + sink), (px + 60, sea - 84 + sink), (px, sea - 76 + sink)], True), P(WHITE))
        cv.drawRect(skia.Rect.MakeLTRB(0, sea, W, H), P('#123A5C', 235))
        pts = [(x, sea + 6 * math.sin(x / 50 + t * 2)) for x in range(0, W + 10, 12)]
        cv.drawPath(poly(pts), P(BLUE, 255, stroke=3))
        a = int(255 * clamp(t / 0.5))
        draw_text(cv, 'NEXT TIME', W / 2, 200, font('monob', 32), ORANGE, a, align='center', tracking=12)
        draw_text(cv, 'THE AIRPORT BUILT ON THE SEA', W / 2, 320, font('bebas', 120), WHITE, a, align='center', tracking=6)
        ks = ease_out(prog(t, t_sink, t_sink + 0.6))
        if ks > 0:
            draw_text(cv, '…AND IT’S SINKING', W / 2, 420, font('bebas', 90), RED, int(255 * ks), align='center', tracking=8)
            ax = 1480
            cv.drawLine(ax, sea - 120, ax, sea - 20, P(RED, int(255 * ks), stroke=6))
            cv.drawPath(poly([(ax - 20, sea - 44), (ax, sea - 20), (ax + 20, sea - 44)]), P(RED, int(255 * ks), stroke=6))
        vignette(cv, 0.5)
    return f

def mg_endscreen(cv, t, d):
    blueprint_bg(cv, t, 0.5)
    a = int(255 * clamp(t / 0.8))
    # placeholders for YouTube end-screen elements (video + subscribe), kept subtle
    for x in (240, 1000):
        r = skia.Rect.MakeXYWH(x, 300, 680, 383)
        cv.drawRoundRect(r, 14, 14, P('#000000', int(120 * a / 255)))
        cv.drawRoundRect(r, 14, 14, P(BLUE, int(90 * a / 255), stroke=2))
    draw_text(cv, 'WATCH NEXT', 580, 270, font('monob', 26), ORANGE, a, align='center', tracking=8)
    draw_text(cv, 'MORE IMPOSSIBLE PROJECTS', 1340, 270, font('monob', 26), ORANGE, a, align='center', tracking=8)
    draw_text(cv, 'THANKS FOR WATCHING', W / 2, 850, font('bebas', 90), WHITE, a, align='center', tracking=10)
    cv.drawPaint(P('#000000', int(255 * ease_in(prog(t, d - 1.2, d)))))
