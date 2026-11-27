import sys, os, subprocess, hashlib
from multiprocessing import Pool
os.environ.setdefault('PYTHONWARNINGS','ignore')
from edl import *

def render_shot(k):
    try:
        return _render_shot(k)
    except Exception as e:
        print('ERR', k, repr(e)[:200], flush=True); return k

def _render_shot(k):
    s = SHOTS[k]
    out = A('shots', shot_key(s) + '.mp4')
    f0, f1 = int(round(s.start * FPS)), int(round(s.end * FPS))
    surf = skia.Surface(W, H)
    cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
           '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-tune', 'film', '-g', '60', out + '.tmp.mp4']
    enc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for g in range(f0, f1):
        t = (g + 0.5) / FPS - s.start
        cv = surf.getCanvas(); cv.clear(C('#000000'))
        s.draw(cv, t, g)
        xf = 0.5
        if s.trans in ('fade', 'flash') and t < xf:
            a = 1 - ease_io(t / xf)
            cv.drawPaint(P('#000000' if s.trans == 'fade' else '#FFFFFF', int(255 * a)))
        fo = getattr(s, 'fade_out', 0)
        if fo and s.end - t - s.start < fo:
            cv.drawPaint(P('#000000', int(255 * clamp(1 - (s.end - s.start - t) / fo))))
        grain(cv, g, 9)
        enc.stdin.write(surf.toarray(colorType=skia.kRGBA_8888_ColorType).tobytes())
    enc.stdin.close(); enc.wait(); s.close()
    os.replace(out + '.tmp.mp4', out)
    return k

if __name__ == '__main__':
    os.makedirs(A('shots'), exist_ok=True)
    sel = sys.argv[1]
    nproc = int(sys.argv[2]) if len(sys.argv) > 2 else 3
    if sel == 'mg': ks = [k for k, s in enumerate(SHOTS) if s.kind == 'mg' and not os.path.exists(A('shots', shot_key(s) + '.mp4'))]
    elif sel == 'ready':
        ks = [k for k, s in enumerate(SHOTS) if (s.kind == 'mg' or not s.src.endswith('.missing')) and not os.path.exists(A('shots', shot_key(s) + '.mp4'))]
    elif sel == 'all': ks = list(range(len(SHOTS)))
    else: ks = [int(x) for x in sel.split(',')]
    if sel != 'mg' and sel!='all' and len(sys.argv) > 3 and sys.argv[3] == 'force': pass
    with Pool(nproc) as p:
        for k in p.imap_unordered(render_shot, ks):
            print('done', k, SHOTS[k].kind, round(SHOTS[k].dur, 1), flush=True)
