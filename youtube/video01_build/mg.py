"""Overlays (on footage) and full-frame motion-graphic scenes."""
from engine import *
import global_land_mask as glm

# =====================================================================
# OVERLAYS
# =====================================================================
def loc_tag(title, sub='', t_in=0.35, hold=None):
    """Top-left location tag: orange bar + mono text."""
    def f(cv, t, d):
        end = hold if hold else d
        a = fade_env(t - t_in, end - t_in, 0.45, 0.4) if t > t_in else 0
        if a <= 0: return
        x = 90 + (1 - ease_out(prog(t, t_in, t_in + 0.6))) * -30
        bw = max(text_w(title, font('monob', 26), 3), text_w(sub, font('mono', 20), 2) if sub else 0) + 60
        cv.drawRect(skia.Rect.MakeXYWH(x - 14, 72, bw + 14, 92 if sub else 64), P('#000000', int(120 * a), blur=8))
        cv.drawRect(skia.Rect.MakeXYWH(x, 86, 6, 64 if sub else 40), P(ORANGE, int(255 * a)))
        draw_text(cv, title, x + 22, 116, font('monob', 26), WHITE, int(255 * a), tracking=3)
        if sub: draw_text(cv, sub, x + 22, 146, font('mono', 20), '#C9D3DF', int(240 * a), tracking=2)
    return f

def archive_tag(text, t_in=0.3):
    def f(cv, t, d):
        a = fade_env(t - t_in, d - t_in, 0.4, 0.4) if t > t_in else 0
        if a <= 0: return
        fnt = font('monob', 20)
        w = text_w(text, fnt, 3)
        r = skia.Rect.MakeXYWH(W - 90 - w - 32, H - 120, w + 32, 44)
        cv.drawRect(r, P('#000000', int(140 * a)))
        cv.drawRect(r, P(WHITE, int(120 * a), stroke=1.2))
        cv.drawCircle(r.left() + 0, r.top(), 0, P(RED))
        draw_text(cv, text, r.left() + 16, r.top() + 29, fnt, WHITE, int(255 * a), tracking=3, shadow=False)
    return f

def name_tag(name, role, t_in=0.4):
    """Lower third for people."""
    def f(cv, t, d):
        a = fade_env(t - t_in, d - t_in, 0.5, 0.4) if t > t_in else 0
        if a <= 0: return
        k = ease_out(prog(t, t_in, t_in + 0.7))
        x, y = 110, H - 210
        cv.drawRect(skia.Rect.MakeXYWH(x, y, 520 * k, 3), P(ORANGE, int(255 * a)))
        draw_text(cv, name, x, y + 62, font('bebas', 64), WHITE, int(255 * a), tracking=2)
        draw_text(cv, role, x, y + 100, font('mono', 22), GREY, int(255 * a), tracking=2)
    return f

def callout(big, small, t_in=0.3, pos='left', color=ORANGE, count=None):
    """Big data number + label. count=(from,to,fmt) animates numbers."""
    def f(cv, t, d):
        a = fade_env(t - t_in, d - t_in, 0.45, 0.4) if t > t_in else 0
        if a <= 0: return
        k = ease_out(prog(t, t_in, t_in + 1.2))
        txt = big
        if count:
            v = lerp(count[0], count[1], k); txt = count[2].format(v)
        fb, fs = font('bebas', 150), font('monob', 26)
        if pos == 'left': x, al = 110, 'left'
        elif pos == 'right': x, al = W - 110, 'right'
        else: x, al = W / 2, 'center'
        y = H - 190
        draw_text(cv, txt, x, y, fb, color, int(255 * a), align=al, tracking=2)
        draw_text(cv, small, x, y + 50, fs, WHITE, int(255 * a), align=al, tracking=4)
    return f

def chapter_card(num, title, t_in=0.15, hold=3.4):
    def f(cv, t, d):
        if t > hold + 0.6: return
        a = fade_env(t - t_in, hold - t_in, 0.5, 0.6) if t > t_in else 0
        if a <= 0: return
        sh = skia.GradientShader.MakeLinear([(0, 0), (W * 0.75, 0)], [C('#000000', int(200 * a)), C('#000000', 0)])
        cv.drawPaint(skia.Paint(Shader=sh))
        k = ease_out(prog(t, t_in, t_in + 0.9))
        x, y = 120, H / 2
        draw_text(cv, f'CHAPTER {num:02d}', x, y - 70, font('monob', 26), ORANGE, int(255 * a), tracking=8)
        cv.drawRect(skia.Rect.MakeXYWH(x, y - 48, 420 * k, 3), P(ORANGE, int(255 * a)))
        fb = font('bebas', 130)
        draw_text(cv, title, x + (1 - k) * 40, y + 80, fb, WHITE, int(255 * a), tracking=4)
    return f

def caption(text, t_in=0.3, size=40, y=None, color=WHITE):
    def f(cv, t, d):
        a = fade_env(t - t_in, d - t_in, 0.5, 0.5) if t > t_in else 0
        if a <= 0: return
        draw_text(cv, text, W / 2, y or H - 120, font('oswald', size), color, int(255 * a), align='center', tracking=3)
    return f

def darken(amount=0.35):
    def f(cv, t, d): cv.drawPaint(P('#000000', int(255 * amount)))
    return f

def title_overlay(cv, t, d):
    cv.drawPaint(P('#000000', int(110 * clamp(t / 0.8))))
    a = fade_env(t - 0.3, d - 0.3, 0.9, 0.7)
    k = ease_out(prog(t, 0.3, 2.2))
    trk = lerp(40, 18, k)
    draw_text(cv, 'THE CHANNEL TUNNEL', W / 2, H / 2 + 40, font('bebas', 190), WHITE, int(255 * a), align='center', tracking=trk, glow='#000000')
    lw = 760 * ease_out(prog(t, 0.8, 2.0))
    cv.drawRect(skia.Rect.MakeXYWH(W / 2 - lw / 2, H / 2 + 75, lw, 3), P(ORANGE, int(255 * a)))
    a2 = fade_env(t - 2.6, d - 2.6, 0.7, 0.7) if t > 2.6 else 0
    draw_text(cv, 'THE PROJECT NOBODY BELIEVED COULD BE BUILT', W / 2, H / 2 + 135, font('monob', 28), GREY, int(255 * a2), align='center', tracking=7)

def memorial_overlay(cv, t, d):
    a = fade_env(t - 4.0, d - 4.0, 1.2, 1.0) if t > 4.0 else 0
    if a <= 0: return
    draw_text(cv, 'IN MEMORY OF THE TEN WORKERS', W / 2, H - 150, font('monob', 30), WHITE, int(255 * a), align='center', tracking=8)
    draw_text(cv, 'WHO LOST THEIR LIVES BUILDING THE CHANNEL TUNNEL', W / 2, H - 105, font('mono', 22), GREY, int(255 * a), align='center', tracking=5)

# =====================================================================
# MAP
# =====================================================================
LON0, LON1, LAT0, LAT1 = -1.4, 3.2, 50.15, 51.85
MW = 3840
KX = MW / ((LON1 - LON0) * math.cos(math.radians(51)))
MH = int((LAT1 - LAT0) * KX)
def geo(lon, lat):
    return ((lon - LON0) * math.cos(math.radians(51)) * KX, (LAT1 - lat) * KX)
_map = None
def map_image():
    global _map
    if _map is not None: return _map
    cache = A('map_cache.png')
    if not os.path.exists(cache):
        xs = np.arange(MW); ys = np.arange(MH)
        lon = LON0 + xs / (KX * math.cos(math.radians(51)))
        lat = LAT1 - ys / KX
        LON, LAT = np.meshgrid(lon, lat)
        land = glm.globe.is_land(LAT, LON)
        from scipy import ndimage
        edge = land ^ ndimage.binary_erosion(land, iterations=3)
        glow = ndimage.gaussian_filter(edge.astype(float), 6)
        img = np.zeros((MH, MW, 3), float)
        sea = np.array([9, 18, 32]); landc = np.array([38, 60, 88])
        img[:] = sea; img[land] = landc
        # hatch on land
        hatch = ((xs[None, :] + ys[:, None]) % 28 < 2) & land
        img[hatch] = landc + 10
        bl = np.array([79, 163, 217])
        img = img + glow[..., None] * bl * 1.6
        img[edge] = bl
        Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(cache)
    _map = load_photo(cache, MW)
    return _map

class MapCam:
    def __init__(self, z, fx, fy):  # z: screen px per map px * (W/MW)^-1 ; focal lon/lat
        self.z = z; self.fx, self.fy = geo(fx, fy)
    def s(self): return W / MW * self.z * 1.0 * (MW / W)  # screen px per map px
    def to_screen(self, lon, lat):
        mx, my = geo(lon, lat); sc = self.scale()
        return (W / 2 + (mx - self.fx) * sc, H / 2 + (my - self.fy) * sc)
    def scale(self): return (W / MW) * self.z
    def draw(self, cv, alpha=255):
        img = map_image(); sc = self.scale()
        dst = skia.Rect.MakeXYWH(W / 2 - self.fx * sc, H / 2 - self.fy * sc, MW * sc, MH * sc)
        p = skia.Paint(); p.setAlphaf(alpha / 255)
        cv.drawImageRect(img, dst, SAMP_L, p)

DOVER, CALAIS = (1.313, 51.127), (1.858, 50.951)
FOLK, COQ = (1.155, 51.096), (1.808, 50.935)
LONDON, PARIS = (-0.12, 51.5), (2.35, 48.85)

def marker(cv, x, y, label, a=255, color=ORANGE, right=True, sub=None, pulse=0):
    if a <= 0: return
    r = 10 + 14 * pulse
    cv.drawCircle(x, y, r, P(color, int(a * 0.25 * (1 - pulse))))
    cv.drawCircle(x, y, 9, P(color, a)); cv.drawCircle(x, y, 9, P(WHITE, a, stroke=2.5))
    fx = x + 22 if right else x - 22
    draw_text(cv, label, fx, y + 10, font('monob', 30), WHITE, a, align='left' if right else 'right', tracking=3)
    if sub: draw_text(cv, sub, fx, y + 42, font('mono', 20), GREY, a, align='left' if right else 'right', tracking=2)

def map_base(cv, t, d, z0=1.0, z1=1.25, focal=(1.55, 51.0)):
    cv.clear(C(NAVY))
    z = lerp(z0, z1, ease_io(t / d))
    cam = MapCam(z, *focal)
    cam.draw(cv)
    return cam

def mg_map33(cv, t, d):
    cam = map_base(cv, t, d, 1.05, 1.45, (1.58, 51.04))
    a = int(255 * clamp(t / 0.5))
    for txt, ll, sz in (('ENGLAND', (0.35, 51.38), 60), ('FRANCE', (2.25, 50.55), 60), ('ENGLISH CHANNEL', (0.6, 50.62), 34)):
        x, y = cam.to_screen(*ll)
        draw_text(cv, txt, x, y, font('bebas', sz), GREY if sz < 50 else WHITE, int(a * (0.6 if sz < 50 else 0.85)), align='center', tracking=10)
    dx, dy = cam.to_screen(*DOVER); cx, cy = cam.to_screen(*CALAIS)
    k = ease_io(prog(t, 0.8, 2.6))
    marker(cv, dx, dy, 'DOVER', int(255 * clamp((t - 0.3) / 0.4)), right=False)
    marker(cv, cx, cy, 'CALAIS', int(255 * clamp((t - 0.6) / 0.4)))
    if k > 0:
        ex, ey = lerp(dx, cx, k), lerp(dy, cy, k)
        cv.drawLine(dx, dy, ex, ey, P(ORANGE, 255, stroke=5))
        cv.drawLine(dx, dy, ex, ey, P(ORANGE, 120, stroke=14, blur=8))
        km = 33 * k
        mx, my = (dx + cx) / 2, (dy + cy) / 2
        a2 = int(255 * clamp((t - 1.0) / 0.4))
        draw_text(cv, f'{km:0.0f} KM', mx + 30, my - 40, font('bebas', 110), ORANGE, a2, tracking=2)
        draw_text(cv, 'AT ITS NARROWEST POINT', mx + 34, my + 0, font('monob', 22), WHITE, a2, tracking=4)
    vignette(cv, 0.5)

def mg_bridge(cv, t, d):
    cam = map_base(cv, t, d, 1.45, 1.6, (1.58, 51.04))
    # shipping lanes (traffic separation): ships move SW->NE (French side) and NE->SW (English side)
    rng = random.Random(3)
    for lane, dirn, off in ((0, 1, -0.06), (1, -1, 0.06)):
        for i in range(14):
            ph = (i / 14 + dirn * t * 0.035 + rng.random() * 0.02) % 1
            lon = lerp(0.3, 2.6, ph); lat = lerp(50.55, 51.35, ph) + off + (0.04 if lane else -0.04)
            x, y = cam.to_screen(lon, lat)
            a = int(220 * clamp(t / 0.6))
            cv.drawCircle(x, y, 5, P(WHITE, a)); cv.drawCircle(x, y, 11, P(BLUE, a // 3))
    a = int(255 * clamp(t / 0.5))
    draw_text(cv, 'HUNDREDS OF SHIPS A DAY', 120, 150, font('bebas', 80), WHITE, a, tracking=3)
    draw_text(cv, 'ONE OF THE BUSIEST SHIPPING LANES ON EARTH', 124, 190, font('monob', 22), GREY, a, tracking=3)
    dx, dy = cam.to_screen(*DOVER); cx, cy = cam.to_screen(*CALAIS)
    marker(cv, dx, dy, 'DOVER', a, right=False); marker(cv, cx, cy, 'CALAIS', a)
    k = ease_io(prog(t, 1.6, 3.6))
    if k > 0:
        pe = poly([(dx, dy), (lerp(dx, cx, k), lerp(dy, cy, k))])
        p = P(BLUE, 255, stroke=6); p.setPathEffect(skia.DashPathEffect.Make([22, 14], 0))
        cv.drawPath(pe, p)
        for i in range(1, 8):
            f = i / 8
            if f < k:
                x, y = lerp(dx, cx, f), lerp(dy, cy, f)
                cv.drawRect(skia.Rect.MakeXYWH(x - 6, y - 6, 12, 12), P(WHITE, 230))
        kx0 = 1 - clamp((t - 4.5) / 0.3)
        draw_text(cv, 'A BRIDGE?', lerp(dx, cx, 0.5) + 40, lerp(dy, cy, 0.5) - 50, font('bebas', 70), BLUE, int(255 * k * kx0), tracking=3)
    kx = ease_out(prog(t, 4.6, 5.0))
    if kx > 0:
        mx, my = lerp(dx, cx, 0.5), lerp(dy, cy, 0.5)
        r = 70 * kx
        cv.drawLine(mx - r, my - r, mx + r, my + r, P(RED, 255, stroke=14))
        cv.drawLine(mx - r, my + r, mx + r, my - r, P(RED, 255, stroke=14))
        draw_text(cv, 'TOO DANGEROUS', mx + 40, my - 50, font('bebas', 80), RED, int(255 * kx), tracking=3)
    vignette(cv, 0.5)

def mg_down(cv, t, d):
    # camera plunges below the sea surface
    k = ease_in(prog(t, 0, d * 0.75))
    cv.clear(C(NAVY))
    off = k * H * 1.2
    # sky/sea surface moving up
    y0 = H * 0.5 - off
    cv.drawRect(skia.Rect.MakeLTRB(0, -2000, W, y0), P('#13263D'))
    cv.drawRect(skia.Rect.MakeLTRB(0, y0, W, y0 + 420), P('#0F3352'))
    cv.drawLine(0, y0, W, y0, P(BLUE, 255, stroke=3))
    cv.drawRect(skia.Rect.MakeLTRB(0, y0 + 420, W, H + 2000), P(MARL))
    for i in range(30):
        yy = y0 + 440 + i * 40
        cv.drawLine(0, yy, W, yy, P('#000000', 40, stroke=2))
    a = int(255 * fade_env(t, d, 0.15, 0.25))
    draw_text(cv, 'DOWN', W / 2, H / 2 + 90, font('bebas', 260), WHITE, a, align='center', tracking=30, glow='#000000')
    ay = H / 2 + 160 + 30 * math.sin(t * 8)
    cv.drawPath(poly([(W / 2 - 34, ay), (W / 2, ay + 40), (W / 2 + 34, ay)]), P(ORANGE, a, stroke=8))
    vignette(cv, 0.6)

def mg_gps(cv, t, d):
    cam = map_base(cv, t, d, 1.3, 1.5, (1.58, 51.04))
    dx, dy = cam.to_screen(*DOVER); cx, cy = cam.to_screen(*CALAIS)
    a = int(255 * clamp(t / 0.5))
    sats = [(380, 120), (980, 70), (1560, 140)]
    for i, (sx, sy) in enumerate(sats):
        sx += 30 * math.sin(t * 0.6 + i);
        k = ease_out(prog(t, 0.3 + i * 0.3, 1.0 + i * 0.3))
        if k <= 0: continue
        for tx, ty in ((dx, dy), (cx, cy)):
            p = P(BLUE, int(170 * k), stroke=2); p.setPathEffect(skia.DashPathEffect.Make([10, 8], -t * 40))
            cv.drawLine(sx, sy, lerp(sx, tx, k), lerp(sy, ty, k), p)
        cv.drawRect(skia.Rect.MakeXYWH(sx - 14, sy - 10, 28, 20), P(WHITE, int(255 * k)))
        cv.drawRect(skia.Rect.MakeXYWH(sx - 52, sy - 5, 32, 10), P(BLUE, int(255 * k)))
        cv.drawRect(skia.Rect.MakeXYWH(sx + 20, sy - 5, 32, 10), P(BLUE, int(255 * k)))
    pulse = (t * 0.8) % 1
    marker(cv, dx, dy, 'UK SURVEY NETWORK', a, right=False, pulse=pulse)
    marker(cv, cx, cy, 'FRENCH SURVEY NETWORK', a, pulse=pulse)
    k = ease_out(prog(t, 2.0, 3.0))
    draw_text(cv, 'ONE SHARED MAP', W / 2, H - 170, font('bebas', 96), ORANGE, int(255 * k), align='center', tracking=6)
    draw_text(cv, 'SAME COORDINATES ON BOTH SIDES OF THE SEA', W / 2, H - 120, font('monob', 24), WHITE, int(255 * k), align='center', tracking=4)
    vignette(cv, 0.5)

# =====================================================================
# GEOLOGICAL CROSS-SECTION
# =====================================================================
SEA_TOP, SEABED = 300, 470
def marl_y(x):  # centre line of the chalk-marl ribbon
    return 640 + 46 * math.sin(x / 260 + 0.6) + 22 * math.sin(x / 113)
MARL_T = 86

def xsection(cv, t, labels=True, layers_k=1.0, highlight_marl=0.0, waves=True):
    blueprint_bg(cv, t, 0.6)
    # sky
    cv.drawRect(skia.Rect.MakeLTRB(0, 0, W, SEA_TOP), P('#0E1D31', 230))
    # sea
    sh = skia.GradientShader.MakeLinear([(0, SEA_TOP), (0, SEABED)], [C('#1A4A73'), C('#0D2B47')])
    cv.drawRect(skia.Rect.MakeLTRB(0, SEA_TOP, W, SEABED + 10), skia.Paint(Shader=sh))
    if waves:
        pts = [(x, SEA_TOP + 6 * math.sin(x / 55 + t * 2.2) + 3 * math.sin(x / 23 - t * 3)) for x in range(0, W + 20, 12)]
        cv.drawPath(poly(pts), P(BLUE, 255, stroke=3))
    # seabed profile
    bed = [(x, SEABED + 14 * math.sin(x / 190) + 8 * math.sin(x / 71)) for x in range(0, W + 20, 10)]
    # layers (reveal top-down with layers_k)
    def band(top_fn, bot_fn, color, alpha=255):
        pts = [(x, top_fn(x)) for x in range(0, W + 20, 10)] + [(x, bot_fn(x)) for x in range(W + 10, -20, -10)]
        cv.drawPath(poly(pts, True), P(color, alpha))
    bedf = lambda x: SEABED + 14 * math.sin(x / 190) + 8 * math.sin(x / 71)
    mt = lambda x: marl_y(x) - MARL_T / 2
    mb = lambda x: marl_y(x) + MARL_T / 2
    ka = int(255 * clamp(layers_k * 3))
    kb_ = int(255 * clamp(layers_k * 3 - 1))
    kc = int(255 * clamp(layers_k * 3 - 2))
    band(bedf, mt, CHALK, ka)
    # fractures in upper chalk
    rng = random.Random(5)
    for i in range(60):
        x = rng.uniform(0, W); y = rng.uniform(bedf(x) + 10, mt(x) - 8)
        cv.drawLine(x, y, x + rng.uniform(-14, 14), y + rng.uniform(6, 18), P('#7D7663', int(ka * 0.8), stroke=2))
    band(mt, mb, MARL, kb_)
    if highlight_marl > 0:
        pts = [(x, mt(x)) for x in range(0, W + 20, 10)] + [(x, mb(x)) for x in range(W + 10, -20, -10)]
        cv.drawPath(poly(pts, True), P(ORANGE, int(110 * highlight_marl)))
        cv.drawPath(poly(pts, True), P(ORANGE, int(255 * highlight_marl), stroke=3))
    band(mb, lambda x: H + 20, CLAY, kc)
    for i in range(20):
        yy = 800 + i * 18
    # England cliff (left) and France coast (right)
    cv.drawPath(poly([(0, 150), (150, 150), (175, SEA_TOP + 30), (215, SEABED + 10), (0, SEABED + 10)], True), P('#E8E2D0'))
    cv.drawPath(poly([(0, 150), (150, 150)]), P('#4E7A3A', 255, stroke=10))
    cv.drawPath(poly([(W, 230), (W - 120, 235), (W - 170, SEA_TOP + 20), (W - 210, SEABED + 10), (W, SEABED + 10)], True), P('#D9D1BB'))
    cv.drawPath(poly([(W, 230), (W - 120, 235)]), P('#4E7A3A', 255, stroke=10))
    if labels:
        draw_text(cv, 'ENGLAND', 40, 120, font('bebas', 56), WHITE, 255, tracking=6)
        draw_text(cv, 'FRANCE', W - 40, 200, font('bebas', 56), WHITE, 255, align='right', tracking=6)
    return mt, mb

def tbm_icon(cv, x, y, facing, t, a=255, scale=1.0):
    L, R = 120 * scale, 26 * scale
    x0 = x - L if facing > 0 else x
    cv.drawRoundRect(skia.Rect.MakeXYWH(x0, y - R, L, 2 * R), 8, 8, P(ORANGE, a))
    cv.drawRoundRect(skia.Rect.MakeXYWH(x0, y - R, L, 2 * R), 8, 8, P(WHITE, a, stroke=2))
    hx = x + 6 * facing
    cv.drawCircle(hx, y, R + 4, P('#2B2B2B', a)); cv.drawCircle(hx, y, R + 4, P(WHITE, a, stroke=2))
    for k in range(6):
        ang = t * 6 + k * math.pi / 3
        cv.drawLine(hx, y, hx + math.cos(ang) * (R + 2) * 0.3, y + math.sin(ang) * (R + 2), P(ORANGE, a, stroke=3))

def tunnel_path(x0, x1, dy=0.0, tilt=0.0):
    pts = []
    n = 60
    for i in range(n + 1):
        x = lerp(x0, x1, i / n)
        pts.append((x, marl_y(x) + dy + tilt * (x - x0)))
    return pts

def draw_tunnel(cv, pts, k, color=ORANGE, width=10, a=255):
    if k <= 0: return None
    n = max(2, int(len(pts) * k))
    seg = pts[:n]
    cv.drawPath(poly(seg), P('#000000', int(a * 0.6), stroke=width + 8))
    cv.drawPath(poly(seg), P(color, a, stroke=width))
    return seg[-1]

def hud(cv, lines, x, y, a=255, size=24, color=WHITE):
    for i, s in enumerate(lines):
        draw_text(cv, s, x, y + i * (size + 14), font('monob', size), color, a, tracking=3)

def mg_two_teams(cv, t, d):
    """Hook: two teams digging blind toward each other, then the miss."""
    xsection(cv, t, labels=True, layers_k=1.0)
    L0, R0 = 220, W - 220
    meet = 960
    phase2 = 55.93 - 45.14  # seconds into scene when the 'miss' starts
    k = ease_io(prog(t, 0.2, phase2 - 0.4)) * 0.82
    lp = tunnel_path(L0, meet); rp = list(reversed(tunnel_path(meet, R0)))
    if t < phase2:
        el = draw_tunnel(cv, lp, k); er = draw_tunnel(cv, rp, k)
        if el: tbm_icon(cv, el[0], el[1], 1, t, scale=0.8)
        if er: tbm_icon(cv, er[0], er[1], -1, t, scale=0.8)
        a = int(255 * clamp((t - 3.3) / 0.4))
        draw_text(cv, 'BLIND.', W / 2, 230, font('bebas', 110), WHITE, a, align='center', tracking=12)
        labs = [('LASERS', 6.6), ('SATELLITES', 7.6), ('MATHEMATICS', 8.8)]
        for i, (s, ts) in enumerate(labs):
            aa = int(255 * clamp((t - ts) / 0.3))
            draw_text(cv, s, 560 + i * 400, 920, font('bebas', 74), ORANGE if i == 2 else WHITE, aa, align='center', tracking=6)
    else:
        t2 = t - phase2
        k2 = ease_io(prog(t2, 0.0, 4.2))
        tl = -0.06 * k2
        lp2 = tunnel_path(L0, meet + 260, dy=0, tilt=tl)
        rp2 = list(reversed(tunnel_path(meet - 260, R0)))
        rp2 = [(x, y + 0.06 * k2 * (R0 - x) * 0.55 + 10 * k2) for x, y in rp2]
        f0l = 0.82 * (meet - L0) / (meet + 260 - L0)
        def run(pts, frac):
            n = max(2, int(len(pts) * frac)); return pts[:n]
        segl = run(lp2, lerp(f0l, 1.0, k2)); segr = run(rp2, lerp(f0l, 1.0, k2))
        for seg, col in ((segl, ORANGE), (segr, ORANGE)):
            cv.drawPath(poly(seg), P('#000000', 150, stroke=18)); cv.drawPath(poly(seg), P(col, 255, stroke=10))
        tbm_icon(cv, segl[-1][0], segl[-1][1], 1, t, scale=0.8)
        tbm_icon(cv, segr[-1][0], segr[-1][1], -1, t, scale=0.8)
        a = int(255 * clamp((t2 - 2.6) / 0.4))
        if a:
            draw_text(cv, 'OFF BY A FEW METERS', W / 2, 230, font('bebas', 96), RED, a, align='center', tracking=8)
            draw_text(cv, 'THE TUNNELS NEVER MEET', W / 2, 280, font('monob', 28), WHITE, a, align='center', tracking=6)
    vignette(cv, 0.45)

def mg_light(cv, t, d):
    cv.clear(C('#0A0A0A'))
    # chalk wall texture
    rng = random.Random(9)
    for i in range(140):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        cv.drawCircle(x, y, rng.uniform(20, 120), P('#3A362D', rng.randint(20, 60), blur=30))
    k = ease_out(prog(t, 0.05, d * 0.9))
    cx, cy = W / 2, H / 2
    r = lerp(6, 260, k)
    for i in range(36):
        ang = i / 36 * 2 * math.pi + t * 0.15
        L = (500 + 400 * math.sin(i * 7.3)) * k
        cv.drawLine(cx, cy, cx + math.cos(ang) * L * 2, cy + math.sin(ang) * L * 2, P('#FFF4DC', int(60 * k), stroke=18 * k + 2, blur=18))
    cv.drawCircle(cx, cy, r * 2.2, P('#FFF1D0', int(140 * k), blur=80))
    cv.drawCircle(cx, cy, r, P('#FFFFFF', 255, blur=20))
    cv.drawPaint(P('#FFFFFF', int(255 * ease_in(prog(t, d - 0.35, d)))))

def mg_date(cv, t, d):
    cv.clear(C('#050608'))
    s = 'DECEMBER 1, 1990'
    n = int(len(s) * clamp(t / 1.2))
    draw_text(cv, s[:n], W / 2 - text_w(s, font('bebas', 150), 14) / 2, H / 2 + 40, font('bebas', 150), WHITE, 255, tracking=14)
    if (t * 2.5) % 1 < 0.6 and n < len(s):
        pass
    a = int(255 * clamp((t - 1.1) / 0.4))
    draw_text(cv, '51°00′N  1°30′E   ·   40 M BELOW THE SEABED', W / 2, H / 2 + 110, font('monob', 26), ORANGE, a, align='center', tracking=5)
    vignette(cv, 0.6)

# ---------- 1802 plan ----------
def mg_favier(cv, t, d):
    blueprint_bg(cv, t)
    a = int(255 * clamp(t / 0.5))
    draw_text(cv, '1802', 120, 170, font('bebas', 120), ORANGE, a, tracking=4)
    draw_text(cv, "ALBERT MATHIEU-FAVIER'S PLAN", 124, 215, font('monob', 26), WHITE, a, tracking=5)
    y_sea, y_bed, y_tun = 430, 600, 700
    k = ease_io(prog(t, 0.3, 2.0))
    # sea outline (blueprint line art)
    pts = [(x, y_sea + 8 * math.sin(x / 50 + t * 2)) for x in range(80, int(lerp(80, W - 80, k)) + 1, 10)]
    if len(pts) > 1: cv.drawPath(poly(pts), P(BLUE, 255, stroke=3))
    bed = [(x, y_bed + 10 * math.sin(x / 140)) for x in range(80, int(lerp(80, W - 80, k)) + 1, 10)]
    if len(bed) > 1: cv.drawPath(poly(bed), P(BLUE, 200, stroke=2))
    # tunnel (double line)
    kt = ease_io(prog(t, 1.0, 3.0))
    x1 = lerp(160, W - 160, kt)
    for yy in (y_tun - 30, y_tun + 30):
        cv.drawLine(160, yy, x1, yy, P(WHITE, 255, stroke=3))
    # oil lamps
    kl = prog(t, 2.6, 4.0)
    for i in range(22):
        x = 200 + i * 72
        if x < x1 and i / 22 < kl:
            cv.drawCircle(x, y_tun - 18, 5, P('#FFC46B', 255)); cv.drawCircle(x, y_tun - 18, 16, P('#FFC46B', 90, blur=10))
    draw_text(cv, 'OIL LAMPS', 220, y_tun + 90, font('monob', 22), '#FFC46B', int(255 * clamp(kl * 2)), tracking=4)
    # chimneys
    kc = prog(t, 4.2, 6.0)
    for i, x in enumerate((440, 700, 1500)):
        kk = clamp(kc * 3 - i)
        if kk <= 0: continue
        top = lerp(y_tun - 30, y_sea - 70, ease_out(kk))
        cv.drawRect(skia.Rect.MakeLTRB(x - 10, top, x + 10, y_tun - 30), P(WHITE, 255, stroke=3))
        if kk >= 1:
            for j in range(3):
                ph = (t * 0.6 + j / 3) % 1
                cv.drawCircle(x + 20 * ph, top - 20 - 60 * ph, 10 + 16 * ph, P(GREY, int(140 * (1 - ph)), stroke=2))
    draw_text(cv, 'AIR CHIMNEYS ABOVE THE WAVES', 1360, y_sea - 90, font('monob', 22), WHITE, int(255 * clamp(kc * 2 - 0.5)), tracking=4)
    # carriage
    kcar = prog(t, 3.0, d)
    if kcar > 0:
        cx = lerp(220, W - 300, kcar); cy = y_tun + 14
        cv.drawRect(skia.Rect.MakeXYWH(cx, cy - 30, 90, 30), P(ORANGE, 255))
        cv.drawCircle(cx + 18, cy + 6, 9, P(WHITE, 255, stroke=3)); cv.drawCircle(cx + 72, cy + 6, 9, P(WHITE, 255, stroke=3))
        # horse (simple)
        hx = cx + 110
        cv.drawRect(skia.Rect.MakeXYWH(hx, cy - 26, 48, 18), P(WHITE, 255))
        cv.drawRect(skia.Rect.MakeXYWH(hx + 40, cy - 44, 12, 24), P(WHITE, 255))
        for lx in (hx + 4, hx + 40):
            cv.drawLine(lx, cy - 8, lx + 6 * math.sin(t * 12), cy + 12, P(WHITE, 255, stroke=4))
        cv.drawLine(cx + 90, cy - 18, hx, cy - 18, P(WHITE, 255, stroke=2))
        draw_text(cv, 'HORSE-DRAWN CARRIAGES', 160, y_tun + 140, font('monob', 22), ORANGE, int(255 * clamp(kcar * 6)), tracking=4)
    # artificial island (at ~10.5s into scene)
    ki = ease_out(prog(t, 10.6, 12.0))
    if ki > 0:
        ix = 960
        isl = [(ix - 180, y_bed), (ix - 110, y_sea - 40 * ki), (ix + 110, y_sea - 40 * ki), (ix + 180, y_bed)]
        cv.drawPath(poly(isl, True), P('#3C5A3A', int(220 * ki)))
        cv.drawPath(poly(isl, True), P(WHITE, int(255 * ki), stroke=3))
        cv.drawLine(ix - 40, y_sea - 40 * ki, ix - 40, y_tun - 30, P(WHITE, int(200 * ki), stroke=3))
        draw_text(cv, 'ARTIFICIAL ISLAND', ix, y_sea - 150, font('bebas', 60), ORANGE, int(255 * ki), align='center', tracking=6)
        draw_text(cv, 'CHANGE HORSES HALFWAY', ix, y_sea - 112, font('monob', 20), WHITE, int(255 * ki), align='center', tracking=4)
    vignette(cv, 0.45)

# ---------- timeline ----------
TL = [('1802', 'FIRST PLAN'), ('1880s', 'DIGGING BEGINS'), ('1975', 'CANCELLED AGAIN'), ('1986', 'TREATY SIGNED')]
def mg_timeline(active, stamp_from=None):
    def f(cv, t, d):
        blueprint_bg(cv, t)
        y = H / 2 + 40
        x0, x1 = 240, W - 240
        k = ease_io(prog(t, 0, 1.0))
        cv.drawLine(x0, y, lerp(x0, x1, k), y, P(GREY, 200, stroke=4))
        for i, (yr, lab) in enumerate(TL):
            x = lerp(x0, x1, i / (len(TL) - 1))
            if lerp(x0, x1, k) < x - 1: continue
            on = i == active
            done = i < active
            col = ORANGE if on else (WHITE if done else GREY)
            a = 255 if (on or done) else 110
            cv.drawCircle(x, y, 18 if on else 12, P(col, a))
            if on:
                pr = (t * 0.9) % 1
                cv.drawCircle(x, y, 18 + 30 * pr, P(ORANGE, int(200 * (1 - pr)), stroke=3))
            draw_text(cv, yr, x, y - 50, font('bebas', 110 if on else 70), col, a, align='center', tracking=3)
            draw_text(cv, lab, x, y + 70, font('monob', 24 if on else 20), col, a, align='center', tracking=4)
            if stamp_from is not None and i in (1, 2) and t > stamp_from + (0 if i == 2 else -0.0) and (i == 2 or active >= 2):
                if i == 2 and active == 2:
                    kk = ease_out(prog(t, stamp_from, stamp_from + 0.25))
                    sc = lerp(1.8, 1.0, kk)
                    cv.save(); cv.translate(x, y + 150); cv.rotate(-8); cv.scale(sc, sc)
                    r = skia.Rect.MakeXYWH(-140, -40, 280, 80)
                    cv.drawRect(r, P(RED, int(255 * kk), stroke=6))
                    draw_text(cv, 'CANCELLED', 0, 22, font('bebas', 64), RED, int(255 * kk), align='center', tracking=6, shadow=False)
                    cv.restore()
        vignette(cv, 0.45)
    return f

def mg_fear(cv, t, d):
    blueprint_bg(cv, t, 0.6)
    # local times: 'Not by geology' 2.02, 'Not by money' 3.39, 'But by fear' 4.59
    items = [('NOT BY GEOLOGY', 2.0, GREY), ('NOT BY MONEY', 3.35, GREY), ('BUT BY FEAR', 4.55, RED)]
    a0 = int(255 * clamp(t / 0.4))
    draw_text(cv, 'IT WAS STOPPED', W / 2, 260, font('monob', 34), WHITE, a0, align='center', tracking=10)
    for i, (s, ts, col) in enumerate(items):
        k = ease_out(prog(t, ts, ts + 0.35))
        if k <= 0: continue
        y = 450 + i * 190
        size = 150 if i == 2 else 120
        draw_text(cv, s, W / 2, y + (1 - k) * 30, font('bebas', size), col, int(255 * k), align='center', tracking=10,
                  glow=RED if i == 2 else None)
        if i < 2:
            w = text_w(s, font('bebas', size), 10)
            kk = ease_out(prog(t, ts + 0.45, ts + 0.75))
            cv.drawLine(W / 2 - w / 2, y - 40, W / 2 - w / 2 + w * kk, y - 40, P(WHITE, 220, stroke=6))
    vignette(cv, 0.5)

def mg_treaty(cv, t, d):
    blueprint_bg(cv, t)
    for i, (src, name, role) in enumerate((('thatcher', 'MARGARET THATCHER', 'PRIME MINISTER · UK'),
                                          ('mitterrand', 'FRANÇOIS MITTERRAND', 'PRESIDENT · FRANCE'))):
        k = ease_out(prog(t, 0.2 + i * 0.4, 1.2 + i * 0.4))
        img = load_photo(A('assets', [f for f in os.listdir(A('assets')) if f.startswith(src + '.')][0]), 1400)
        fw, fh = 440, 560
        x = (W / 2 - 560 - fw / 2) if i == 0 else (W / 2 + 560 - fw / 2)
        x += (1 - k) * (-200 if i == 0 else 200)
        y = 170
        r = skia.Rect.MakeXYWH(x, y, fw, fh)
        p = skia.Paint(); p.setColorFilter(grade_filter('archive')); p.setAlphaf(k)
        cv.drawRect(r.makeOutset(3, 3), P('#000000', int(170 * k), blur=20))
        draw_cover(cv, img, 1.0 + 0.05 * t / d, 0.5, 0.32, p, rect=(x, y, fw, fh))
        cv.drawRect(r, P(WHITE, int(200 * k), stroke=2))
        draw_text(cv, name, x + fw / 2, y + fh + 64, font('bebas', 54), WHITE, int(255 * k), align='center', tracking=3)
        draw_text(cv, role, x + fw / 2, y + fh + 100, font('mono', 20), GREY, int(255 * k), align='center', tracking=3)
    k = ease_out(prog(t, 2.0, 2.6))
    sc = lerp(1.6, 1.0, k)
    cv.save(); cv.translate(W / 2, 430); cv.scale(sc, sc)
    draw_text(cv, '1986', 0, 0, font('bebas', 150), ORANGE, int(255 * k), align='center', tracking=4)
    draw_text(cv, 'TREATY OF', 0, 70, font('monob', 26), WHITE, int(255 * k), align='center', tracking=8)
    draw_text(cv, 'CANTERBURY', 0, 120, font('bebas', 64), WHITE, int(255 * k), align='center', tracking=8)
    cv.restore()
    k2 = ease_out(prog(t, 10.4, 10.9))
    if k2 > 0:
        r = skia.Rect.MakeXYWH(W / 2 - 230, 700, 460, 86)
        cv.drawRect(r, P(RED, int(230 * k2)))
        draw_text(cv, 'ONE CONDITION', W / 2, 765, font('bebas', 70), WHITE, int(255 * k2), align='center', tracking=8, shadow=False)
    vignette(cv, 0.45)

def mg_penny(cv, t, d):
    blueprint_bg(cv, t)
    k = ease_out(prog(t, 0.1, 0.5))
    draw_text(cv, '£0', W / 2, H / 2 + 60, font('bebas', 380), ORANGE, int(255 * k), align='center', tracking=4, glow=ORANGE)
    draw_text(cv, 'OF PUBLIC MONEY', W / 2, H / 2 + 140, font('monob', 40), WHITE, int(255 * k), align='center', tracking=10)
    k2 = ease_out(prog(t, 2.6, 3.2))
    draw_text(cv, '100% PRIVATELY FINANCED', W / 2, H / 2 + 230, font('bebas', 70), GREY, int(255 * k2), align='center', tracking=8)
    vignette(cv, 0.5)

def mg_geology(cv, t, d):
    lk = ease_io(prog(t, 0.0, 2.6))
    hk = ease_out(prog(t, 3.9, 4.7))
    mt, mb = xsection(cv, t, labels=False, layers_k=lk, highlight_marl=hk)
    lab = [('SEA', SEA_TOP + 90, 0.0, BLUE), ('FRACTURED CHALK', 530, 0.25, CHALK), ('CHALK MARL', 650, 0.55, ORANGE), ('GAULT CLAY', 860, 0.85, '#B0A38A')]
    for s, y, ts, col in lab:
        a = int(255 * clamp((lk - ts) * 4)) if s != 'CHALK MARL' else int(255 * clamp((t - 3.9) / 0.4))
        if a <= 0: continue
        x = W - 560
        fnt = font('bebas', 72 if s == 'CHALK MARL' else 48)
        tw = text_w(s, fnt, 5)
        cv.drawRoundRect(skia.Rect.MakeXYWH(x - 16, y - fnt.getSize() * 0.82, tw + 32, fnt.getSize() * 0.98), 6, 6, P('#0B1626', int(a * 0.8)))
        cv.drawLine(x - 160, y - 18, x - 20, y - 18, P(WHITE, a, stroke=2)); cv.drawCircle(x - 160, y - 18, 6, P(WHITE, a))
        draw_text(cv, s, x, y, fnt, col, a, tracking=5)
    vignette(cv, 0.45)

def mg_watertight(cv, t, d):
    blueprint_bg(cv, t)
    # block of chalk marl
    bx, by, bw, bh = 260, 500, 760, 360
    cv.drawRect(skia.Rect.MakeXYWH(bx, by, bw, bh), P(MARL))
    rng = random.Random(2)
    for i in range(90):
        x, y = rng.uniform(bx, bx + bw), rng.uniform(by, by + bh)
        cv.drawCircle(x, y, rng.uniform(2, 6), P('#7A6E52', 200))
    cv.drawRect(skia.Rect.MakeXYWH(bx, by, bw, bh), P(WHITE, 200, stroke=3))
    draw_text(cv, 'CHALK MARL', bx + bw / 2, by + bh + 70, font('bebas', 60), ORANGE, 255, align='center', tracking=6)
    # water drops bouncing off
    for i in range(9):
        x = bx + 60 + i * 80
        ph = (t * 0.9 + i * 0.17) % 1
        if ph < 0.6:
            y = lerp(250, by - 10, ph / 0.6); a = 255
        else:
            q = (ph - 0.6) / 0.4; y = by - 10 - 80 * math.sin(q * math.pi); a = int(255 * (1 - q))
            x += 30 * q
        cv.drawCircle(x, y, 9, P(BLUE, a)); cv.drawCircle(x, y, 18, P(BLUE, a // 4, blur=6))
    draw_text(cv, 'SEAWATER', bx + bw / 2, 220, font('monob', 26), BLUE, 255, align='center', tracking=6)
    items = [('SOFT ENOUGH TO CUT', 0.3), ('TOUGH', 2.2), ('LARGELY WATERTIGHT', 3.0)]
    for i, (s, ts) in enumerate(items):
        k = ease_out(prog(t, ts, ts + 0.4))
        y = 470 + i * 120
        cv.drawCircle(1180, y - 20, 26, P('#2FA36B', int(255 * k)))
        cv.drawPath(poly([(1166, y - 20), (1177, y - 9), (1196, y - 32)]), P(WHITE, int(255 * k), stroke=5))
        draw_text(cv, s, 1230, y, font('bebas', 64), WHITE, int(255 * k), tracking=4)
    vignette(cv, 0.45)

def mg_ribbon(cv, t, d):
    mt, mb = xsection(cv, t, labels=True, layers_k=1.0, highlight_marl=0.6 + 0.4 * math.sin(t * 2) ** 2)
    a = int(255 * clamp((t - 0.2) / 0.5))
    draw_text(cv, 'IT BENDS, DIPS AND RISES', W / 2, 250, font('bebas', 70), WHITE, a if t < 5.6 else int(a * clamp((6.2 - t) / 0.6)), align='center', tracking=6)
    # tunnel follows the ribbon (starts ~5.7s in: "So the tunnel couldn't be straight")
    k = ease_io(prog(t, 6.0, 12.5))
    pts = tunnel_path(230, W - 230)
    e = draw_tunnel(cv, pts, k, ORANGE, 10)
    if e: tbm_icon(cv, e[0], e[1], 1, t, scale=0.7)
    if 5.6 < t:
        a2 = int(255 * clamp((t - 6.0) / 0.5))
        draw_text(cv, 'THE ROUTE FOLLOWS THE ROCK', W / 2, 250, font('bebas', 70), ORANGE, a2, align='center', tracking=6)
    # deepest point marker (~15.4s)
    kd = ease_out(prog(t, 15.0, 15.8))
    if kd > 0:
        xs = max(range(700, 1500, 5), key=lambda x: marl_y(x))
        yd = marl_y(xs)
        cv.drawLine(xs, SEA_TOP, xs, lerp(SEA_TOP, yd, kd), P(WHITE, 230, stroke=3))
        cv.drawLine(xs - 20, SEA_TOP, xs + 20, SEA_TOP, P(WHITE, 230, stroke=3))
        cv.drawLine(xs - 20, yd, xs + 20, yd, P(WHITE, int(230 * kd), stroke=3))
        cv.drawRoundRect(skia.Rect.MakeXYWH(xs + 24, (SEA_TOP + yd) / 2 - 80, 330, 160), 8, 8, P('#0B1626', int(200 * kd)))
        draw_text(cv, '75 M', xs + 40, (SEA_TOP + yd) / 2 + 20, font('bebas', 110), ORANGE, int(255 * kd), tracking=3)
        draw_text(cv, 'BELOW SEA LEVEL', xs + 44, (SEA_TOP + yd) / 2 + 60, font('monob', 24), WHITE, int(255 * kd), tracking=4)
    vignette(cv, 0.45)

# ---------- three tunnels ----------
def mg_three(cv, t, d):
    blueprint_bg(cv, t)
    cv.drawRect(skia.Rect.MakeLTRB(0, 0, W, H), P(MARL, 60))
    k0 = ease_out(prog(t, 0.0, 0.5))
    draw_text(cv, 'NOT ONE TUNNEL — THREE', W / 2, 150, font('bebas', 90), WHITE, int(255 * k0), align='center', tracking=8)
    specs = [(560, 600, 210, 'RAIL TUNNEL', 'TRAINS TO FRANCE', 2.0), (1360, 600, 210, 'RAIL TUNNEL', 'TRAINS TO ENGLAND', 2.6), (960, 640, 125, 'SERVICE TUNNEL', 'MAINTENANCE · ESCAPE ROUTE', 8.2)]
    for cx, cy, r, name, sub, ts in specs:
        k = ease_out(prog(t, ts, ts + 0.8))
        if k <= 0: continue
        rr = r * lerp(0.6, 1.0, k)
        cv.drawCircle(cx, cy, rr + 16, P('#2A2A2A', int(255 * k)))
        cv.drawCircle(cx, cy, rr, P('#1A2638', int(255 * k)))
        cv.drawCircle(cx, cy, rr + 16, P(WHITE, int(220 * k), stroke=3))
        cv.drawCircle(cx, cy, rr, P(BLUE, int(255 * k), stroke=2))
        if r > 150:
            # floor + train
            cv.drawLine(cx - rr * 0.8, cy + rr * 0.55, cx + rr * 0.8, cy + rr * 0.55, P(GREY, int(255 * k), stroke=4))
            tr = skia.Rect.MakeLTRB(cx - rr * 0.55, cy - rr * 0.55, cx + rr * 0.55, cy + rr * 0.5)
            cv.drawRoundRect(tr, 20, 20, P(ORANGE if 'FRANCE' in sub else WHITE, int(200 * k)))
            cv.drawLine(cx, cy - rr - 16, cx, cy - rr * 0.55, P(WHITE, int(150 * k), stroke=2))
            # dimension
            kd = ease_out(prog(t, 3.4, 4.2))
            yy = cy + rr + 60
            cv.drawLine(cx - rr, yy, cx - rr + 2 * rr * kd, yy, P(ORANGE, int(255 * kd), stroke=3))
            cv.drawLine(cx - rr, yy - 12, cx - rr, yy + 12, P(ORANGE, int(255 * kd), stroke=3))
            if kd >= 1: cv.drawLine(cx + rr, yy - 12, cx + rr, yy + 12, P(ORANGE, 255, stroke=3))
            draw_text(cv, '≈ 7.6 M', cx, yy + 52, font('bebas', 52), ORANGE, int(255 * kd), align='center', tracking=3)
        else:
            cv.drawRect(skia.Rect.MakeXYWH(cx - 50, cy + 30, 100, 40), P(WHITE, int(200 * k)))
        ty = cy - r - 70
        draw_text(cv, name, cx, ty, font('bebas', 54 if r > 150 else 50), ORANGE if r < 150 else WHITE, int(255 * k), align='center', tracking=4)
        draw_text(cv, sub, cx, ty + 34 if r > 150 else cy + r + 70, font('monob', 20), GREY if r > 150 else WHITE, int(255 * k), align='center', tracking=3)
    vignette(cv, 0.45)

def mg_crosspassage(cv, t, d):
    blueprint_bg(cv, t)
    ys = [(380, 'RAIL TUNNEL', WHITE, 26), (540, 'SERVICE TUNNEL', ORANGE, 16), (700, 'RAIL TUNNEL', WHITE, 26)]
    k = ease_io(prog(t, 0, 0.8))
    for y, lab, col, wdt in ys:
        cv.drawLine(80, y, lerp(80, W - 80, k), y, P(col, 230, stroke=wdt))
        cv.drawLine(80, y, lerp(80, W - 80, k), y, P(NAVY, 255, stroke=wdt - 8))
        draw_text(cv, lab, 100, y - 26, font('monob', 20), col, int(255 * k), tracking=4)
    step = 360
    n = 0
    for i, x in enumerate(range(240, W - 80, step)):
        kk = ease_out(prog(t, 0.8 + i * 0.35, 1.2 + i * 0.35))
        if kk <= 0: continue
        cv.drawLine(x, 380 + 14, x, lerp(394, 700 - 14, kk), P(BLUE, 255, stroke=10))
        n += 1
    kd = ease_out(prog(t, 2.0, 2.6))
    x0, x1 = 240, 240 + step
    yy = 820
    cv.drawLine(x0, yy, lerp(x0, x1, kd), yy, P(ORANGE, int(255 * kd), stroke=3))
    cv.drawLine(x0, yy - 14, x0, yy + 14, P(ORANGE, int(255 * kd), stroke=3)); cv.drawLine(x1, yy - 14, x1, yy + 14, P(ORANGE, int(255 * kd), stroke=3))
    draw_text(cv, 'EVERY 375 M', (x0 + x1) / 2, yy + 70, font('bebas', 64), ORANGE, int(255 * kd), align='center', tracking=4)
    draw_text(cv, 'CROSS-PASSAGES', W / 2 + 200, 190, font('bebas', 96), WHITE, int(255 * k), align='center', tracking=8)
    # escaping person icons
    ke = prog(t, 3.2, d)
    if ke > 0:
        for j in range(3):
            px = 240 + step * 2 + 18 * j
            py = lerp(700 - 30, 560, clamp(ke * 1.6 - j * 0.2))
            cv.drawCircle(px, py - 18, 7, P('#2FA36B')); cv.drawLine(px, py - 10, px, py + 10, P('#2FA36B', 255, stroke=5))
        cv.drawRoundRect(skia.Rect.MakeXYWH(240 + step * 2 + 44, 596, 420, 48), 6, 6, P('#0B1626', int(230 * clamp(ke * 3))))
        draw_text(cv, 'WALK TO SAFETY IN MINUTES', 240 + step * 2 + 60, 630, font('monob', 22), '#7CD6A6', int(255 * clamp(ke * 3)), tracking=3)
    vignette(cv, 0.45)

def mg_eleven(cv, t, d):
    blueprint_bg(cv, t)
    k0 = ease_out(prog(t, 0, 0.4))
    draw_text(cv, '11', 260, 470, font('bebas', 360), ORANGE, int(255 * k0), align='center', tracking=0, glow=ORANGE)
    draw_text(cv, 'TUNNEL BORING', 470, 340, font('bebas', 100), WHITE, int(255 * k0), tracking=6)
    draw_text(cv, 'MACHINES', 470, 440, font('bebas', 100), WHITE, int(255 * k0), tracking=6)
    for i in range(11):
        kk = ease_out(prog(t, 0.2 + i * 0.07, 0.5 + i * 0.07))
        x = 1180 + (i % 4) * 160; y = 270 + (i // 4) * 90
        if kk > 0: tbm_icon(cv, x + 60, y, 1, t, int(255 * kk), 0.55)
    # football field comparison (from ~1.9s: "Some longer than two football fields")
    k = ease_io(prog(t, 2.2, 3.6))
    y = 720
    for j in range(2):
        fx = 200 + j * 760
        r = skia.Rect.MakeXYWH(fx, y, 740, 160)
        cv.drawRect(r, P('#1F5E36', int(220 * k))); cv.drawRect(r, P(WHITE, int(200 * k), stroke=3))
        cv.drawLine(fx + 370, y, fx + 370, y + 160, P(WHITE, int(200 * k), stroke=3)); cv.drawCircle(fx + 370, y + 80, 36, P(WHITE, int(200 * k), stroke=3))
    draw_text(cv, '2 × FOOTBALL FIELDS', 200, y + 220, font('monob', 26), WHITE, int(255 * k), tracking=4)
    kb = ease_io(prog(t, 3.6, 5.6))
    bar = skia.Rect.MakeXYWH(200, y - 90, lerp(0, 1560, kb), 60)
    cv.drawRoundRect(bar, 10, 10, P(ORANGE, 255 if kb > 0 else 0))
    if kb > 0:
        draw_text(cv, 'ONE TBM + ITS SUPPORT TRAIN', 220, y - 48, font('monob', 24), '#1A1A1A', 255, tracking=3, shadow=False)
    vignette(cv, 0.45)

def mg_split(cv, t, d):
    blueprint_bg(cv, t)
    k = ease_out(prog(t, 0, 0.6))
    cv.drawLine(W / 2, 120, W / 2, lerp(120, H - 120, k), P(WHITE, 160, stroke=2))
    for side, (title, lines, ts, col) in enumerate((('FRENCH SIDE', ['WET, BROKEN ROCK', 'CLOSED-FACE MACHINES', 'SEALED · PRESSURE-PROOF'], 4.4, BLUE),
                                                  ('BRITISH SIDE', ['DRIER, STABLE CHALK', 'OPEN-FACE MACHINES', 'FASTER · LESS PROTECTED'], 19.5, ORANGE))):
        cx = W / 4 if side == 0 else 3 * W / 4
        ka = ease_out(prog(t, 0.3 + side * 0.3, 0.9 + side * 0.3))
        draw_text(cv, title, cx, 260, font('bebas', 100), col, int(255 * ka), align='center', tracking=8)
        for i, s in enumerate(lines):
            kk = ease_out(prog(t, ts + i * 0.9, ts + i * 0.9 + 0.4))
            draw_text(cv, s, cx, 450 + i * 110, font('bebas', 64), WHITE, int(255 * kk), align='center', tracking=4)
    vignette(cv, 0.45)

def mg_risk(cv, t, d):
    blueprint_bg(cv, t, 0.5)
    k = ease_out(prog(t, 0.05, 0.4))
    cx, cy = W / 2, 430
    tri = poly([(cx, cy - 170 * k), (cx - 190 * k, cy + 150 * k), (cx + 190 * k, cy + 150 * k)], True)
    cv.drawPath(tri, P('#F5B700', int(255 * k)))
    draw_text(cv, '!', cx, cy + 110, font('bebas', 240), '#1A1A1A', int(255 * k), align='center', shadow=False)
    draw_text(cv, 'A CALCULATED RISK', cx, 760, font('bebas', 120), WHITE, int(255 * k), align='center', tracking=8)
    k2 = ease_out(prog(t, 1.6, 2.0))
    draw_text(cv, '...THAT ALMOST BACKFIRED', cx, 850, font('monob', 34), RED, int(255 * k2), align='center', tracking=6)
    vignette(cv, 0.5)

def mg_progress(cv, t, d):
    blueprint_bg(cv, t)
    x0, y0, x1, y1 = 260, 820, W - 260, 300
    cv.drawLine(x0, y0, x1, y0, P(WHITE, 200, stroke=3)); cv.drawLine(x0, y0, x0, y1, P(WHITE, 200, stroke=3))
    draw_text(cv, 'METERS DUG PER DAY', x0, y1 - 30, font('monob', 24), GREY, 255, tracking=4)
    draw_text(cv, 'TIME', x1, y0 + 50, font('monob', 24), GREY, 255, align='right', tracking=4)
    k = ease_io(prog(t, 0.2, 3.6))
    pts = []
    for i in range(101):
        f = i / 100
        v = 0.75 if f < 0.25 else (0.75 * math.exp(-(f - 0.25) * 9) + 0.06 + 0.02 * math.sin(f * 40))
        pts.append((lerp(x0, x1, f), lerp(y0, y1, v)))
    n = max(2, int(len(pts) * k))
    cv.drawPath(poly(pts[:n]), P(RED, 255, stroke=7))
    cv.drawPath(poly(pts[:n]), P(RED, 100, stroke=20, blur=10))
    a = int(255 * clamp((t - 2.6) / 0.4))
    draw_text(cv, 'SLOWED TO A CRAWL', (x0 + x1) / 2 + 200, 560, font('bebas', 110), RED, a, align='center', tracking=6)
    vignette(cv, 0.45)

def mg_budget(cv, t, d):
    blueprint_bg(cv, t)
    k0 = ease_out(prog(t, 0.0, 0.4))
    draw_text(cv, 'MONEY', W / 2, 250, font('bebas', 150), WHITE, int(255 * k0), align='center', tracking=20)
    base = 820
    # original budget bar
    k1 = ease_out(prog(t, 0.9, 1.6))
    bw = 260
    xb1, xb2 = 620, 1040
    h1 = 220 * k1
    cv.drawRect(skia.Rect.MakeLTRB(xb1, base - h1, xb1 + bw, base), P(BLUE, 255))
    draw_text(cv, 'ORIGINAL BUDGET', xb1 + bw / 2, base + 50, font('monob', 22), WHITE, int(255 * k1), align='center', tracking=3)
    k2 = ease_io(prog(t, 2.0, d - 0.6))
    h2 = 220 * k1 + 260 * k2 + 6 * math.sin(t * 9) * k2
    cv.drawRect(skia.Rect.MakeLTRB(xb2, base - h2, xb2 + bw, base), P(RED, int(255 * k1)))
    draw_text(cv, 'REAL COST', xb2 + bw / 2, base + 50, font('monob', 22), WHITE, int(255 * k1), align='center', tracking=3)
    if k2 > 0:
        draw_text(cv, '+ MILLIONS', xb2 + bw + 40, base - h2 + 60, font('bebas', 80), RED, int(255 * clamp(k2 * 4)), tracking=4)
        draw_text(cv, 'EVERY WEEK OF DELAY', xb2 + bw + 44, base - h2 + 100, font('monob', 22), WHITE, int(255 * clamp(k2 * 4)), tracking=3)
    cv.drawLine(480, base, 1500, base, P(WHITE, 200, stroke=3))
    vignette(cv, 0.45)

def mg_approach(cv, t, d):
    xsection(cv, t, labels=True, layers_k=1.0)
    L0, R0 = 220, W - 220
    k = ease_io(prog(t, 0.0, d))
    kk = lerp(0.12, 0.93, k)
    lp = tunnel_path(L0, 960); rp = list(reversed(tunnel_path(960, R0)))
    el = draw_tunnel(cv, lp, kk); er = draw_tunnel(cv, rp, kk)
    tbm_icon(cv, el[0], el[1], 1, t, scale=0.8); tbm_icon(cv, er[0], er[1], -1, t, scale=0.8)
    gap_km = max(0.5, (er[0] - el[0]) / (R0 - L0) * 38)
    a = int(255 * clamp(t / 0.5))
    draw_text(cv, f'{gap_km:.1f} KM', W / 2, 250, font('bebas', 130), ORANGE, a, align='center', tracking=6)
    draw_text(cv, 'STILL BETWEEN THEM', W / 2, 290, font('monob', 24), WHITE, a, align='center', tracking=6)
    # "no line of sight"
    vignette(cv, 0.45)

def mg_laser(cv, t, d):
    cv.clear(C('#06090F'))
    vx, vy = W / 2, H / 2 - 20
    # tunnel rings receding
    for i in range(18):
        z = ((i + (t * 1.2) % 1) / 18)
        s = 1 / (0.08 + z * 1.6)
        rx, ry = 120 * s, 110 * s
        a = int(clamp(1 - z) * 200)
        cv.drawOval(skia.Rect.MakeLTRB(vx - rx, vy - ry, vx + rx, vy + ry), P(BLUE, a // 2, stroke=2))
    for ang in range(0, 360, 30):
        r = math.radians(ang)
        cv.drawLine(vx, vy, vx + math.cos(r) * 1400, vy + math.sin(r) * 1300, P(BLUE, 30, stroke=1))
    # laser beam from bottom-left station to target near VP
    sx, sy = 420, 880
    tx, ty = vx + 30, vy + 40
    k = ease_out(prog(t, 0.3, 1.0))
    ex, ey = lerp(sx, tx, k), lerp(sy, ty, k)
    cv.drawLine(sx, sy, ex, ey, P('#FF2D2D', 255, stroke=3))
    cv.drawLine(sx, sy, ex, ey, P('#FF2D2D', 140, stroke=14, blur=10))
    cv.drawRect(skia.Rect.MakeXYWH(sx - 30, sy - 20, 60, 40), P(GREY))
    if k >= 1:
        cv.drawCircle(tx, ty, 12, P('#FF2D2D', 255, blur=6))
    # target crosshair
    cr = 46
    cv.drawCircle(tx, ty, cr, P(WHITE, 220, stroke=2)); cv.drawLine(tx - cr - 20, ty, tx + cr + 20, ty, P(WHITE, 220, stroke=2)); cv.drawLine(tx, ty - cr - 20, tx, ty + cr + 20, P(WHITE, 220, stroke=2))
    a = int(255 * clamp((t - 1.0) / 0.4))
    jitter = lambda s: f'{(math.sin(t * 7 + s) * 0.006):+.3f}'
    hud(cv, ['LASER GUIDANCE · TBM POSITION', f'OFFSET X  {jitter(1)} M', f'OFFSET Y  {jitter(2.2)} M', 'STATUS    ON COURSE'], 1240, 820, a, 24, WHITE)
    draw_text(cv, 'LASER GUIDANCE', 120, 170, font('bebas', 96), '#FF4D4D', a, tracking=8)
    vignette(cv, 0.5)
