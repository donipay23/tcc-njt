from mg2 import *
TW, TH = 1280, 720
def save(surf, name):
    surf.makeImageSnapshot().save(name, skia.kPNG)
# Option A: real photo of the tunnel midpoint + bold text
s = skia.Surface(TW, TH); cv = s.getCanvas()
img = load_photo(A('assets', 'service_mid.jpg'), 1920)
p = skia.Paint(); p.setColorFilter(grade_filter('doc'))
draw_cover(cv, img, 1.25, 0.62, 0.42, p, rect=(0, 0, TW, TH))
cv.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, 0), (TW * 0.75, 0)], [C('#000000', 235), C('#000000', 0)])))
draw_text(cv, 'DUG UNDER', 60, 300, font('bebas', 200), WHITE, 255, tracking=4, glow='#000000')
draw_text(cv, 'THE SEA', 60, 480, font('bebas', 200), ORANGE, 255, tracking=4, glow='#000000')
cv.drawRoundRect(skia.Rect.MakeXYWH(64, 530, 430, 70), 8, 8, P(RED))
draw_text(cv, 'AND ALMOST FAILED', 82, 582, font('bebas', 60), WHITE, 255, tracking=3, shadow=False)
save(s, 'thumbnail_A.png')
# Option B: cross-section graphic with sea above the tunnel
big = skia.Surface(W, H); c2 = big.getCanvas(); xsection(c2, 1.0, labels=False)
pts = tunnel_path(230, W - 230); draw_tunnel(c2, pts, 1.0, ORANGE, 14)
e = pts[len(pts) // 2]; tbm_icon(c2, e[0], e[1], 1, 0.3, 255, 1.3)
s = skia.Surface(TW, TH); cv = s.getCanvas()
cv.drawImageRect(big.makeImageSnapshot(), skia.Rect.MakeXYWH(0, 0, TW, TH), SAMP_L)
cv.drawPaint(P('#000000', 40))
draw_text(cv, '200 YEARS', TW / 2, 150, font('bebas', 150), WHITE, 255, align='center', tracking=6, glow='#000000')
draw_text(cv, 'TO DIG THIS', TW / 2, 290, font('bebas', 120), ORANGE, 255, align='center', tracking=6, glow='#000000')
save(s, 'thumbnail_B.png')
