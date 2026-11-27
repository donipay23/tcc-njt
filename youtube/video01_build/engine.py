"""Small documentary render engine: footage + photos (Ken Burns) + skia motion graphics."""
import math, os, subprocess, json, random
import numpy as np
import skia
from PIL import Image, ImageFilter

W, H, FPS = 1920, 1080, 30
HERE = os.path.dirname(os.path.abspath(__file__))
A = lambda *p: os.path.join(HERE, *p)

# ---------- palette ----------
def C(hexs, a=255):
    hexs = hexs.lstrip('#')
    return skia.Color(int(hexs[0:2], 16), int(hexs[2:4], 16), int(hexs[4:6], 16), int(a))
NAVY, NAVY2 = '#0B1626', '#0F1C2E'
ORANGE, BLUE, WHITE, RED, GREY = '#FF7A1A', '#4FA3D9', '#F2F2F2', '#E5484D', '#8A9BB0'
CHALK, MARL, CLAY = '#CFC8B4', '#9C8F6E', '#5E5546'

# ---------- fonts ----------
_tf = {}
def TF(name):
    if name not in _tf:
        p = {'bebas': A('fonts/f1.ttf'), 'oswald': A('fonts/f2.ttf'), 'oswaldb': A('fonts/f3.ttf'),
             'mono': A('fonts/f4.ttf'), 'monob': A('fonts/f5.ttf'),
             'inter': '/usr/share/fonts/opentype/inter/Inter-Medium.otf',
             'interb': '/usr/share/fonts/opentype/inter/Inter-Bold.otf',
             'interl': '/usr/share/fonts/opentype/inter/Inter-Light.otf'}[name]
        _tf[name] = skia.Typeface.MakeFromFile(p)
    return _tf[name]

def font(name, size):
    f = skia.Font(TF(name), size)
    f.setEdging(skia.Font.Edging.kAntiAlias)
    f.setSubpixel(True)
    return f

# ---------- easing ----------
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease_out(x): x = clamp(x); return 1 - (1 - x) ** 3
def ease_in(x): x = clamp(x); return x ** 3
def ease_io(x): x = clamp(x); return 0.5 - 0.5 * math.cos(math.pi * x)
def prog(t, a, b): return clamp((t - a) / max(1e-6, b - a))
def lerp(a, b, x): return a + (b - a) * x

def fade_env(t, dur, fin=0.4, fout=0.4):
    return clamp(min(t / fin if fin else 1, (dur - t) / fout if fout else 1))

# ---------- paint helpers ----------
def P(color, a=None, stroke=None, aa=True, cap=None, blur=None):
    p = skia.Paint(AntiAlias=aa)
    p.setColor(C(color, 255 if a is None else a) if isinstance(color, str) else color)
    if stroke is not None:
        p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(stroke)
        p.setStrokeCap(cap or skia.Paint.kRound_Cap); p.setStrokeJoin(skia.Paint.kRound_Join)
    if blur:
        p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    return p

def text_w(s, f, tracking=0):
    return f.measureText(s) + tracking * max(0, len(s) - 1)

def draw_text(cv, s, x, y, f, color=WHITE, a=255, align='left', tracking=0, shadow=True, glow=None):
    """y = baseline. tracking in px between letters."""
    w = text_w(s, f, tracking)
    if align == 'center': x -= w / 2
    elif align == 'right': x -= w
    if a <= 0: return w
    def _draw(paint, dx=0, dy=0):
        if tracking == 0:
            cv.drawString(s, x + dx, y + dy, f, paint)
        else:
            cx = x
            for ch in s:
                cv.drawString(ch, cx + dx, y + dy, f, paint)
                cx += f.measureText(ch) + tracking
    if shadow:
        _draw(P('#000000', int(a * 0.55), blur=6), 0, 3)
    if glow:
        _draw(P(glow, int(a * 0.6), blur=14))
    _draw(P(color, a))
    return w

def trim_path(path, t0, t1):
    """Return the sub-path between fractions t0..t1 of total length."""
    meas = skia.PathMeasure(path, False)
    total, out = 0.0, skia.Path()
    lens = []
    while True:
        lens.append(meas.getLength())
        if not meas.nextContour(): break
    total = sum(lens)
    meas = skia.PathMeasure(path, False)
    a, b = t0 * total, t1 * total
    acc = 0.0
    for L in lens:
        s, e = max(a - acc, 0), min(b - acc, L)
        if e > s: meas.getSegment(s, e, out, True)
        acc += L
        if not meas.nextContour(): break
    return out

def poly(pts, close=False):
    p = skia.Path(); p.moveTo(*pts[0])
    for q in pts[1:]: p.lineTo(*q)
    if close: p.close()
    return p

# ---------- backgrounds ----------
_grid_cache = {}
def blueprint_bg(cv, t=0, alpha=1.0, drift=True):
    cv.clear(C(NAVY))
    sh = skia.GradientShader.MakeRadial((W * 0.5, H * 0.45), W * 0.75,
                                         [C('#16304F'), C(NAVY)], [0, 1])
    cv.drawPaint(skia.Paint(Shader=sh))
    off = (t * 6) % 40 if drift else 0
    pf = P(BLUE, int(18 * alpha), stroke=1)
    pb = P(BLUE, int(34 * alpha), stroke=1)
    x = -off
    i = 0
    while x < W + 40:
        cv.drawLine(x, 0, x, H, pb if (round((x + off) / 40) % 5 == 0) else pf); x += 40
    y = -off
    while y < H + 40:
        cv.drawLine(0, y, W, y, pb if (round((y + off) / 40) % 5 == 0) else pf); y += 40

def vignette(cv, strength=0.55):
    sh = skia.GradientShader.MakeRadial((W / 2, H / 2), W * 0.72,
                                         [C('#000000', 0), C('#000000', 0), C('#000000', int(255 * strength))], [0, 0.55, 1])
    cv.drawPaint(skia.Paint(Shader=sh))

_grain = None
def grain(cv, frame, amount=14):
    global _grain
    if _grain is None:
        rng = np.random.default_rng(7)
        _grain = []
        for k in range(6):
            n = rng.integers(0, 255, (540, 960), dtype=np.uint8)
            rgba = np.dstack([n, n, n, np.full_like(n, 255)])
            _grain.append(skia.Image.fromarray(np.ascontiguousarray(rgba), colorType=skia.kRGBA_8888_ColorType))
    p = skia.Paint(); p.setAlphaf(amount / 255); p.setBlendMode(skia.BlendMode.kOverlay)
    cv.drawImageRect(_grain[frame % 6], skia.Rect(0, 0, W, H), skia.SamplingOptions(), p)

# ---------- color grades ----------
def grade_filter(kind):
    if kind is None: return None
    def sat_m(s):
        lr, lg, lb = 0.2126, 0.7152, 0.0722
        return np.array([[lr*(1-s)+s, lg*(1-s), lb*(1-s)], [lr*(1-s), lg*(1-s)+s, lb*(1-s)], [lr*(1-s), lg*(1-s), lb*(1-s)+s]])
    presets = {  # saturation, contrast, brightness offset, tint rgb (added), gain rgb
        'doc':     (0.86, 1.10, -0.02, (0.00, 0.005, 0.02), (1.02, 1.0, 0.97)),
        'cold':    (0.70, 1.12, -0.05, (-0.01, 0.01, 0.04), (0.95, 1.0, 1.06)),
        'dark':    (0.65, 1.15, -0.16, (-0.01, 0.0, 0.03), (0.95, 0.98, 1.05)),
        'warm':    (0.92, 1.06, -0.01, (0.02, 0.01, -0.01), (1.04, 1.0, 0.94)),
        'archive': (0.0, 1.10, -0.02, (0.05, 0.03, -0.01), (1.04, 1.0, 0.88)),
        'none':    (1.0, 1.0, 0.0, (0, 0, 0), (1, 1, 1)),
    }
    s, c, b, tint, gain = presets[kind]
    M = sat_m(s) * np.array(gain)[:, None] * c
    off = [(0.5 - 0.5 * c) + b + tint[i] for i in range(3)]
    m = [M[0][0], M[0][1], M[0][2], 0, off[0],
         M[1][0], M[1][1], M[1][2], 0, off[1],
         M[2][0], M[2][1], M[2][2], 0, off[2],
         0, 0, 0, 1, 0]
    return skia.ColorFilters.Matrix([float(v) for v in m])

# ---------- sources ----------
class VideoSrc:
    """Sequential decoder of a footage segment, scaled to cover (with margin for push-ins)."""
    MARGIN = 1.12
    def __init__(self, path, ss, dur, speed=1.0, hflip=False, crop=None):
        self.path, self.ss, self.dur, self.speed, self.hflip, self.crop = path, ss, dur, speed, hflip, crop
        self.w, self.h = int(W * self.MARGIN) // 2 * 2, int(H * self.MARGIN) // 2 * 2
        self.proc, self.idx, self.last = None, -1, None
    _dur_cache = {}
    def _open(self):
        if self.path not in VideoSrc._dur_cache:
            r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', self.path], capture_output=True, text=True)
            VideoSrc._dur_cache[self.path] = float(r.stdout.strip() or 0)
        D = VideoSrc._dur_cache[self.path]
        need = self.dur * self.speed + 0.4
        if D and self.ss + need > D:
            span = max(0.5, D - need)
            self.ss = self.ss % span
        vf = []
        if self.crop: vf.append(self.crop)
        if self.speed != 1.0: vf.append(f'setpts=PTS/{self.speed}')
        vf += [f'scale={self.w}:{self.h}:force_original_aspect_ratio=increase:flags=lanczos',
               f'crop={self.w}:{self.h}', f'fps={FPS}']
        if self.hflip: vf.append('hflip')
        cmd = ['ffmpeg', '-v', 'error', '-ss', f'{self.ss:.3f}', '-i', self.path, '-t', f'{self.dur + 1.5:.3f}',
               '-vf', ','.join(vf), '-pix_fmt', 'rgba', '-f', 'rawvideo', '-']
        self.proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, bufsize=10**8)
    def frame(self, k):
        if self.proc is None: self._open()
        n = self.w * self.h * 4
        while self.idx < k:
            buf = self.proc.stdout.read(n)
            if len(buf) < n: break
            self.last = buf; self.idx += 1
        arr = np.frombuffer(self.last, np.uint8).reshape(self.h, self.w, 4)
        return skia.Image.fromarray(np.ascontiguousarray(arr), colorType=skia.kRGBA_8888_ColorType)
    def close(self):
        if self.proc: self.proc.kill(); self.proc = None

_photo_cache = {}
def load_photo(path, maxw=3000, blur=False):
    key = (path, maxw, blur)
    if key in _photo_cache: return _photo_cache[key]
    im = Image.open(path).convert('RGB')
    if im.width > maxw: im = im.resize((maxw, int(im.height * maxw / im.width)), Image.LANCZOS)
    if blur:
        im = im.resize((480, int(480 * im.height / im.width)), Image.LANCZOS).filter(ImageFilter.GaussianBlur(14))
    arr = np.array(im.convert('RGBA'))
    img = skia.Image.fromarray(np.ascontiguousarray(arr), colorType=skia.kRGBA_8888_ColorType)
    _photo_cache[key] = img
    return img

SAMP = skia.SamplingOptions(skia.CubicResampler.Mitchell())
SAMP_L = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)

def draw_cover(cv, img, zoom=1.0, cx=0.5, cy=0.5, paint=None, rect=None):
    """Draw image covering rect (default full frame) with zoom and focal point (0..1 in image)."""
    rx, ry, rw, rh = rect or (0, 0, W, H)
    iw, ih = img.width(), img.height()
    s = max(rw / iw, rh / ih) * zoom
    vw, vh = rw / s, rh / s
    x0 = clamp(cx * iw - vw / 2, 0, iw - vw); y0 = clamp(cy * ih - vh / 2, 0, ih - vh)
    cv.drawImageRect(img, skia.Rect.MakeXYWH(x0, y0, vw, vh), skia.Rect.MakeXYWH(rx, ry, rw, rh), SAMP_L, paint,
                     skia.Canvas.kFast_SrcRectConstraint)

# ---------- shots ----------
class Shot:
    """kind: video | photo | mg.  t is local seconds."""
    def __init__(self, start, end, kind, src=None, ss=0.0, kb=None, grade='doc', overlays=(), mg=None,
                 trans='cut', speed=1.0, mode='cover', hflip=False, crop=None, label=''):
        self.start, self.end, self.kind, self.src, self.ss = start, end, kind, src, ss
        self.kb = kb or {}
        self.grade, self.overlays, self.mg, self.trans = grade, list(overlays), mg, trans
        self.speed, self.mode, self.hflip, self.crop, self.label = speed, mode, hflip, crop, label
        self._vs = None
    @property
    def dur(self): return self.end - self.start
    def draw(self, cv, t, frame):
        d = self.dur
        if self.kind == 'mg':
            self.mg(cv, t, d)
        else:
            kb = self.kb
            x = ease_io(t / d) if kb.get('ease', True) else clamp(t / d)
            z = lerp(kb.get('z0', 1.0), kb.get('z1', 1.06), x)
            cx = lerp(kb.get('x0', 0.5), kb.get('x1', 0.5), x)
            cy = lerp(kb.get('y0', 0.5), kb.get('y1', 0.5), x)
            paint = skia.Paint(); gf = grade_filter(self.grade)
            if gf: paint.setColorFilter(gf)
            if self.kind == 'video':
                if self._vs is None:
                    self._vs = VideoSrc(A('assets', self.src), self.ss, d + 0.8, self.speed, self.hflip, self.crop)
                img = self._vs.frame(int(round(t * FPS)))
                draw_cover(cv, img, z, cx, cy, paint)
            else:
                path = A('assets', self.src)
                if self.mode == 'fit':
                    bg = load_photo(path, blur=True)
                    bp = skia.Paint(); bp.setColorFilter(grade_filter('dark'))
                    draw_cover(cv, bg, 1.1, 0.5, 0.5, bp)
                    cv.drawPaint(P('#000000', 90))
                    img = load_photo(path, 2200)
                    iw, ih = img.width(), img.height()
                    fh = H * 0.86 * z; fw = fh * iw / ih
                    if fw > W * 0.9 * z: fw = W * 0.9 * z; fh = fw * ih / iw
                    ox = (cx - 0.5) * 80; oy = (cy - 0.5) * 60
                    r = skia.Rect.MakeXYWH(W / 2 - fw / 2 + ox, H / 2 - fh / 2 + oy, fw, fh)
                    cv.drawRect(r.makeOutset(4, 4), P('#000000', 160, blur=26))
                    cv.drawImageRect(img, r, SAMP_L, paint)
                    cv.drawRect(r, P(WHITE, 40, stroke=1.5))
                else:
                    img = load_photo(path, 3200)
                    draw_cover(cv, img, z, cx, cy, paint)
            vignette(cv, 0.5)
        for ov in self.overlays:
            ov(cv, t, d)
    def close(self):
        if self._vs: self._vs.close(); self._vs = None

# ---------- timeline render ----------
def render_range(shots, t0, t1, out, xfade=0.5):
    n = int(round((t1 - t0) * FPS))
    surf = skia.Surface(W, H)
    cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
           '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-tune', 'film', out]
    enc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    shots = sorted(shots, key=lambda s: s.start)
    fadecv = skia.Surface(W, H)
    for i in range(n):
        T = t0 + (i + 0.5) / FPS
        cur = None
        for k, s in enumerate(shots):
            if s.start <= T < s.end: cur = k; break
        if cur is None: cur = len(shots) - 1 if T >= shots[-1].start else 0
        s = shots[cur]
        cv = surf.getCanvas(); cv.clear(C('#000000'))
        tl = T - s.start
        s.draw(cv, tl, i)
        # transitions into s
        if s.trans in ('xfade', 'fade', 'flash') and tl < xfade and cur > 0:
            a = 1 - ease_io(tl / xfade)
            if s.trans == 'xfade':
                prev = shots[cur - 1]
                fc = fadecv.getCanvas(); fc.clear(C('#000000'))
                prev.draw(fc, T - prev.start, i)
                img = fadecv.makeImageSnapshot()
                p = skia.Paint(); p.setAlphaf(a)
                cv.drawImage(img, 0, 0, SAMP_L, p)
            elif s.trans == 'fade':
                cv.drawPaint(P('#000000', int(255 * a)))
            else:
                cv.drawPaint(P('#FFFFFF', int(255 * a)))
        if s.trans == 'fadeout_end' or getattr(s, 'fade_out', 0):
            fo = getattr(s, 'fade_out', 0.6)
            if s.end - T < fo: cv.drawPaint(P('#000000', int(255 * (1 - (s.end - T) / fo))))
        grain(cv, i, 10)
        # close finished shots
        for k2, s2 in enumerate(shots):
            if s2.end + xfade + 0.5 < T and s2._vs: s2.close()
        arr = surf.toarray(colorType=skia.kRGBA_8888_ColorType)
        enc.stdin.write(arr.tobytes())
    enc.stdin.close(); enc.wait()
    for s in shots: s.close()

def shot_key(s):
    import hashlib
    ov = [getattr(o, '__qualname__', '') + repr(getattr(o, '__closure__', None) and [c.cell_contents for c in o.__closure__ if isinstance(c.cell_contents, (str, int, float, tuple))]) for o in s.overlays]
    spec = repr((round(s.start, 3), round(s.end, 3), s.kind, s.src, s.ss, sorted(s.kb.items()), s.grade, ov,
                 getattr(s.mg, '__qualname__', None), s.mg and getattr(s.mg, '__closure__', None) and [c.cell_contents for c in s.mg.__closure__ if isinstance(c.cell_contents, (str, int, float))],
                 s.trans, s.speed, s.mode, getattr(s, 'fade_out', 0)))
    return hashlib.sha1(spec.encode()).hexdigest()[:12]
