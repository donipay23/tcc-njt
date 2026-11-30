"""Edit decision list, timed to the voice-over sentences (sents.json)."""
import json, os, glob
from mg2 import *

S = json.load(open(A('sents_all.json')))
def B(i):
    """Cut point just before sentence i (middle of the pause)."""
    if i <= 0: return 0.0
    if i >= len(S): return VO_END + 0.9
    return round((S[i - 1]['end'] + S[i]['start']) / 2, 3)
VO_END = S[-1]['end']
END = round(VO_END + 0.9 + 12.0, 2)
def Lt(i, a): return S[i]['start'] - a

def f(asset):
    m = [p for p in glob.glob(A('assets', asset + '.*')) if not p.endswith(('.part', '.skip'))]
    return os.path.basename(m[0]) if m else asset + '.missing'

# when a Commons download is unavailable (rate-limited), substitute similar footage we already have
FALLBACK = {
    'karawanken': [('v', 'shuttleE', 40), ('v', 'shuttleD', 5), ('v', 'shuttleB', 2), ('v', 'shuttleA', 32)],
    'blackwall': [('v', 'shuttleC', 8), ('v', 'shuttleD', 26), ('v', 'shuttleB', 13), ('v', 'shuttleE', 47), ('v', 'shuttleA', 42)],
    'drip': [('v', 'storm', 54), ('v', 'waves3', 4), ('v', 'storm', 14), ('v', 'waves3', 12)],
    'waves1': [('v', 'waves3', 0)], 'waves5': [('v', 'storm', 58)], 'waves8': [('v', 'waves3', 9)],
    'fog_ferry': [('v', 'container', 18)], 'seafloor': [('v', 'telmo', 150), ('v', 'waves3', 14)], 'mons': [('p', 'cliffs9', 0), ('p', 'samphire', 0)],
    'conveyor': [('v', 'tbm_saigon', 12), ('v', 'tbm_saigon', 86), ('v', 'tbm_saigon', 2)], 'rockdrill': [('p', 'beaumont', 0), ('p', 'tbm_exhibit', 0), ('p', 'contractor_train', 0), ('p', 'dover1882a', 0)],
    'gnss': [('p', 'iss_eng', 0)], 'tbm_model': [('v', 'tbm_saigon', 80), ('v', 'tbm_saigon', 5)], 'ferry_calais': [('v', 'telmo', 75)],
    'container': [('v', 'telmo', 40)], 'storm': [('v', 'telmo', 10)],
}
PFALLBACK = {'wolseley': 'dover1882a', 'terminal_construct': 'contractor_train', 'shakes_modern': 'cliffs9',
             'dover_castle': 'cliffs_kent', 'along1990': 'exhibit1989', 'cliffs8': 'cliffs4'}
_used_fb = {}
LOGO_CROP = {'tbm_saigon': dict(z0=1.22, z1=1.3, x0=0.62, x1=0.6, y0=0.62, y1=0.62),
             'tbm_camp': dict(z0=1.22, z1=1.3, x0=0.4, x1=0.4, y0=0.62, y1=0.62),
             'tbm_wheel': dict(z0=1.25, z1=1.32, x0=0.45, x1=0.45, y0=0.6, y1=0.6)}
def _crop_logo(s):
    k = s.src.split('.')[0]
    if k in LOGO_CROP and s.kb.get('z0', 1.0) < 1.2:
        s.kb = dict(LOGO_CROP[k])
    return s
def V(a, b, asset, ss, **kw):
    if f(asset).endswith('.missing') and asset in FALLBACK:
        m = _used_fb.get(asset, 0); _used_fb[asset] = m + 1
        opts = FALLBACK[asset]
        kind, alt, ass = opts[m % len(opts)]
        n = m // len(opts)
        if kind == 'p':
            kw.pop('speed', None)
            kw['kb'] = dict(z0=1.04 + 0.03 * (n % 3), z1=1.14 + 0.03 * (n % 3), x0=0.45, x1=0.55)
            if alt in ('beaumont', 'dover1882a'): kw['mode'] = 'fit'; kw['grade'] = 'archive'
            return Shot(a, b, 'photo', f(alt), **kw)
        return _crop_logo(Shot(a, b, 'video', f(alt), ss=ass + 3.7 * n, **kw))
    s = Shot(a, b, 'video', f(asset), ss=ss, **kw)
    return _crop_logo(s)
def Ph(a, b, asset, **kw):
    kw.setdefault('kb', dict(z0=1.04, z1=1.14))
    if f(asset).endswith('.missing') and asset in PFALLBACK:
        asset = PFALLBACK[asset]
    return Shot(a, b, 'photo', f(asset), **kw)
def M(a, b, fn, **kw):
    return Shot(a, b, 'mg', mg=fn, **kw)

def split(a, b, n):
    return [a + (b - a) * k / n for k in range(n + 1)]

def build():
    sh = []
    add = sh.append
    # ---------------- HOOK ----------------
    add(M(0, B(1), mg_date))
    x = split(B(1), B(2), 2)
    add(V(x[0], x[1], 'karawanken', 4, grade='dark', kb=dict(z0=1.12, z1=1.0), trans='fade'))
    add(V(x[1], x[2], 'drip', 6, grade='dark', kb=dict(z0=1.0, z1=1.08)))
    add(V(B(2), B(3), 'waves1', 2, grade='cold'))
    add(V(B(3), B(4), 'container', 6, grade='cold'))
    add(V(B(4), B(5), 'storm', 10, grade='cold', kb=dict(z0=1.0, z1=1.1)))
    add(V(B(5), B(6), 'blackwall', 30, grade='dark', kb=dict(z0=1.0, z1=1.1)))
    add(Ph(B(6), B(8), 'blancnez', grade='cold', kb=dict(z0=1.0, z1=1.12, x0=0.45, x1=0.55),
           overlays=[loc_tag('FRANCE', 'CAP BLANC-NEZ · PAS-DE-CALAIS', 1.6)]))
    add(Ph(B(8), B(9), 'modis', grade='doc', kb=dict(z0=1.0, z1=1.25), overlays=[loc_tag('STRAIT OF DOVER', 'SEEN FROM ORBIT')]))
    add(Ph(B(9), B(10), 'napoleon', mode='fit', grade='warm', kb=dict(z0=1.0, z1=1.05), overlays=[archive_tag('EMPERORS')]))
    add(Ph(B(10), B(11), 'dover_castle', grade='doc', kb=dict(z0=1.0, z1=1.1), overlays=[archive_tag('GENERALS')]))
    add(Ph(B(11), B(12), 'site1991', grade='doc', kb=dict(z0=1.0, z1=1.12), overlays=[archive_tag('GOVERNMENTS')]))
    add(M(B(12), B(17), mg_two_teams))
    add(V(B(17), B(18), 'seafloor', 5, grade='dark'))
    add(V(B(18), B(19), 'tbm_wheel', 8, grade='dark', kb=dict(z0=1.25, z1=1.4, x0=0.42, x1=0.48, y0=0.6, y1=0.58)))
    add(M(B(19), B(20), mg_light))
    add(V(B(20), B(21), 'es_speed1', 2, grade='doc', trans='flash'))
    x = split(B(21), B(22), 2)
    add(V(x[0], x[1], 'es_comfort', 26, grade='doc'))
    add(V(x[1], x[2], 'shuttleE', 2, grade='doc'))
    add(V(B(22), B(25), 'shuttleE', 12, grade='dark', kb=dict(z0=1.0, z1=1.12), overlays=[title_overlay]))
    # ---------------- CH1 the water ----------------
    add(Ph(B(25), B(26), 'cliffs_ferry', grade='doc', kb=dict(z0=1.0, z1=1.1, x0=0.4, x1=0.6),
           overlays=[chapter_card(1, 'THE WATER BETWEEN')], trans='fade'))
    add(M(B(26), B(27), mg_map33))
    add(Ph(B(27), B(28), 'cliffs_kent', grade='doc', kb=dict(z0=1.02, z1=1.14), overlays=[loc_tag('WHITE CLIFFS OF DOVER', 'KENT, ENGLAND')]))
    add(V(B(28), B(30), 'fog_ferry', 2, grade='cold'))
    add(V(B(30), B(31), 'storm', 42, grade='cold'))
    add(V(B(31), B(32), 'waves3', 3, grade='cold', kb=dict(z0=1.08, z1=1.0)))
    x = split(B(32), B(33), 2)
    add(V(x[0], x[1], 'ferry_calais', 2, grade='doc', overlays=[loc_tag('PORT OF CALAIS', 'FRANCE')]))
    add(V(x[1], x[2], 'telmo', 30, grade='doc'))
    add(M(B(33), B(34), mg_bridge))
    add(Ph(B(34), B(35), 'cliffs4', grade='doc', kb=dict(z0=1.0, z1=1.12, y0=0.4, y1=0.6)))
    add(M(B(35), B(36), mg_down))
    # ---------------- CH2 the dream ----------------
    add(Ph(B(36), B(37), 'shakes1849', grade='warm', kb=dict(z0=1.0, z1=1.1),
           overlays=[chapter_card(2, 'A 200-YEAR-OLD DREAM')], trans='fade'))
    add(M(B(37), B(39), mg_favier))
    add(Ph(B(39), B(41), 'napoleon', mode='fit', grade='warm', kb=dict(z0=1.0, z1=1.08),
           overlays=[name_tag('NAPOLEON BONAPARTE', 'FIRST CONSUL OF FRANCE · 1802', 1.0)]))
    add(Ph(B(41), B(42), 'shakes1849', grade='warm', kb=dict(z0=1.12, z1=1.0, x0=0.3, x1=0.6)))
    add(Ph(B(42), B(44), 'trafalgar', grade='warm', kb=dict(z0=1.0, z1=1.15, x0=0.4, x1=0.55), overlays=[archive_tag('WAR · 1803')]))
    add(M(B(44), B(45), mg_timeline(1)))
    add(Ph(B(45), B(46), 'dover1882b', mode='fit', grade='archive', kb=dict(z0=1.06, z1=1.0, y0=0.6, y1=0.4), overlays=[archive_tag('DOVER · 1880s')]))
    x = split(B(46), B(48), 2)
    add(Ph(x[0], x[1], 'beaumont', mode='fit', grade='archive', kb=dict(z0=1.0, z1=1.06),
           overlays=[name_tag('BEAUMONT-ENGLISH MACHINE', 'COMPRESSED-AIR TUNNEL BORER · 1880s', 0.6)]))
    add(Ph(x[1], x[2], 'dover1882a', mode='fit', grade='archive', kb=dict(z0=1.0, z1=1.06), overlays=[archive_tag('ARCHIVE · 1882')]))
    add(Ph(B(48), B(50), 'breakfast1882', grade='archive', kb=dict(z0=1.0, z1=1.12), overlays=[archive_tag('INSIDE THE TUNNEL · 1882')]))
    add(M(B(50), B(54), mg_fear))
    add(Ph(B(54), B(55), 'dover_castle', grade='doc', kb=dict(z0=1.12, z1=1.0, x0=0.6, x1=0.45),
           overlays=[name_tag('MILITARY FEARS', 'THE TUNNEL AS AN INVASION ROUTE · 1882', 0.5)]))
    add(Ph(B(55), B(56), 'cliffs_kent', grade='doc', kb=dict(z0=1.0, z1=1.12, x0=0.3, x1=0.5)))
    add(Ph(B(56), B(57), 'cliffs9', grade='doc', kb=dict(z0=1.12, z1=1.0)))
    add(Ph(B(57), B(60), 'dover1882b', mode='fit', grade='archive', kb=dict(z0=1.0, z1=1.08)))
    add(V(B(60), B(61), 'karawanken', 12, grade='dark', kb=dict(z0=1.0, z1=1.1)))
    add(M(B(61), B(64), mg_timeline(2, stamp_from=8.6)))
    add(V(B(64), B(65), 'blackwall', 80, grade='dark'))
    add(Ph(B(65), B(68), 'exhibit1989', grade='doc', kb=dict(z0=1.0, z1=1.12), overlays=[archive_tag('FOLKESTONE · 1989')]))
    add(V(B(68), B(69), 'es_speed2', 4, grade='doc'))
    # ---------------- CH3 no public money ----------------
    add(M(B(69), B(73), mg_treaty, trans='fade', overlays=[chapter_card(3, 'NO PUBLIC MONEY', 0.1, 2.6)]))
    add(M(B(73), B(74), mg_penny))
    x = split(B(74), B(76), 3)
    add(Ph(x[0], x[1], 'terminal_hill', grade='doc', kb=dict(z0=1.0, z1=1.1, x0=0.3, x1=0.6),
           overlays=[chapter_card(3, 'NO PUBLIC MONEY', 0.0, 2.6)]))
    add(Ph(x[1], x[2], 'site1991', grade='doc', kb=dict(z0=1.12, z1=1.0)))
    add(Ph(x[2], x[3], 'terminal_construct', grade='doc', kb=dict(z0=1.0, z1=1.1)))
    add(V(B(76), B(77), 'tbm_camp', 3, grade='doc', kb=dict(z0=1.22, z1=1.28, x0=0.4, x1=0.42, y0=0.62, y1=0.62)))
    add(Ph(B(77), B(78), 'shuttle_photo', grade='doc', kb=dict(z0=1.0, z1=1.1),
           overlays=[callout('EUROTUNNEL', 'OWNER & OPERATOR', 0.4, 'left', ORANGE)]))
    add(Ph(B(78), B(79), 'contractor_train', grade='doc', kb=dict(z0=1.0, z1=1.1),
           overlays=[callout('TRANSMANCHE LINK', '10 BRITISH & FRENCH BUILDERS', 0.4, 'left', ORANGE)]))
    add(V(B(79), B(80), 'waves5', 2, grade='cold'))
    add(V(B(80), B(82), 'seafloor', 22, grade='dark', kb=dict(z0=1.0, z1=1.12)))
    # ---------------- CH4 the secret layer ----------------
    add(V(B(82), B(83), 'mons', 2, grade='doc', overlays=[chapter_card(4, 'THE SECRET LAYER')], trans='fade'))
    add(V(B(83), B(84), 'rockdrill', 200, grade='archive'))
    add(M(B(84), B(87), mg_geology))
    add(V(B(87), B(88), 'mons', 9, grade='doc', kb=dict(z0=1.15, z1=1.0)))
    add(M(B(88), B(90), mg_watertight))
    add(Ph(B(90), B(92), 'cliffs8' if os.path.exists(A('assets', 'cliffs8.jpg')) else 'cliffs4', grade='doc', kb=dict(z0=1.2, z1=1.05)))
    add(M(B(92), B(96), mg_ribbon))
    x = split(B(96), B(98), 2)
    add(V(x[0], x[1], 'drip', 20, grade='dark', kb=dict(z0=1.0, z1=1.1)))
    add(V(x[1], x[2], 'waves8', 2, grade='dark'))
    # ---------------- CH5 the machines ----------------
    add(Ph(B(98), B(99), 'portal_coq', grade='doc', kb=dict(z0=1.0, z1=1.1),
           overlays=[chapter_card(5, 'THE MACHINES', 0.0, 1.9)], trans='fade'))
    add(M(B(99), B(102), mg_three))
    add(M(B(102), B(103), mg_crosspassage))
    add(Ph(B(103), B(104), 'service_mid', grade='doc', kb=dict(z0=1.0, z1=1.12), overlays=[loc_tag('SERVICE TUNNEL', 'MID-POINT UNDER THE CHANNEL')]))
    add(Ph(B(104), B(105), 'tbm_exhibit', grade='doc', kb=dict(z0=1.0, z1=1.12), overlays=[archive_tag('CHANNEL TUNNEL TBM · 1992')]))
    add(M(B(105), B(107), mg_eleven))
    x = split(B(107), B(108), 2)
    add(V(x[0], x[1], 'tbm_wheel', 14, grade='doc', kb=dict(z0=1.25, z1=1.32, x0=0.45, x1=0.45, y0=0.6, y1=0.6)))
    add(V(x[1], x[2], 'tbm_model', 4, grade='doc'))
    add(V(B(108), B(109), 'conveyor', 2, grade='doc'))
    x = split(B(109), B(110), 3)
    add(V(x[0], x[1], 'tbm_model', 15, grade='doc'))
    add(V(x[1], x[2], 'tbm_camp', 14, grade='doc', kb=dict(z0=1.22, z1=1.3, x0=0.4, x1=0.4, y0=0.62, y1=0.62)))
    add(V(x[2], x[3], 'tbm_saigon', 41, grade='doc', kb=dict(z0=1.05, z1=1.12)))
    x = split(B(110), B(112), 2)
    add(V(x[0], x[1], 'tbm_camp', 25, grade='doc', kb=dict(z0=1.25, z1=1.25, x0=0.35, x1=0.45, y0=0.62, y1=0.62)))
    add(V(x[1], x[2], 'conveyor', 7, grade='doc'))
    add(M(B(112), B(114), mg_split))
    add(Ph(B(114), B(115), 'tgv_portal', grade='doc', kb=dict(z0=1.0, z1=1.12), overlays=[loc_tag('COQUELLES', 'FRENCH PORTAL · NEAR CALAIS')]))
    add(Ph(B(115), B(117), 'shakes_modern', grade='doc', kb=dict(z0=1.0, z1=1.12), overlays=[loc_tag('SHAKESPEARE CLIFF', 'BRITISH WORKSITE · DOVER')]))
    add(Ph(B(117), B(118), 'along1990', grade='doc', kb=dict(z0=1.0, z1=1.1), overlays=[archive_tag('DOVER · 1990')]))
    add(M(B(118), B(120), mg_risk))
    # ---------------- CH6 the crisis ----------------
    add(V(B(120), B(121), 'blackwall', 120, grade='dark', overlays=[chapter_card(6, 'THE CRISIS')], trans='fade'))
    add(V(B(121), B(123), 'drip', 30, grade='dark', kb=dict(z0=1.0, z1=1.12)))
    x = split(B(123), B(124), 2)
    add(V(x[0], x[1], 'karawanken', 2, grade='dark'))
    add(V(x[1], x[2], 'drip', 40, grade='dark', kb=dict(z0=1.1, z1=1.0)))
    add(M(B(124), B(126), mg_progress))
    x = split(B(126), B(128), 2)
    add(V(x[0], x[1], 'rockdrill', 400, grade='archive'))
    add(V(x[1], x[2], 'tbm_camp', 5, grade='dark', kb=dict(z0=1.25, z1=1.3, x0=0.4, x1=0.4, y0=0.62, y1=0.62)))
    add(Ph(B(128), B(129), 'terminal_hill', grade='doc', kb=dict(z0=1.12, z1=1.02, x0=0.6, x1=0.5)))
    add(M(B(129), B(132), mg_budget))
    x = split(B(132), B(134), 3)
    add(Ph(x[0], x[1], 'terminal_construct', grade='doc', kb=dict(z0=1.1, z1=1.0)))
    add(Ph(x[1], x[2], 'site1991', grade='doc', kb=dict(z0=1.0, z1=1.15, x0=0.7, x1=0.5)))
    add(Ph(x[2], x[3], 'exhibit1989', grade='doc', kb=dict(z0=1.15, z1=1.05)))
    add(Ph(B(134), B(137), 'memorial', grade='cold', kb=dict(z0=1.0, z1=1.15), overlays=[memorial_overlay]))
    add(V(B(137), B(139), 'tbm_saigon', 12, grade='doc'))
    add(V(B(139), B(140), 'rockdrill', 600, grade='archive'))
    add(V(B(140), B(141), 'tbm_camp', 20, grade='doc', kb=dict(z0=1.22, z1=1.32, x0=0.4, x1=0.4, y0=0.62, y1=0.62)))
    add(V(B(141), B(143), 'conveyor', 4, grade='doc', speed=1.0))
    # ---------------- CH7 meeting in the dark ----------------
    add(V(B(143), B(144), 'blackwall', 150, grade='dark', overlays=[chapter_card(7, 'MEETING IN THE DARK')], trans='fade'))
    add(M(B(144), B(145), mg_approach))
    add(V(B(145), B(148), 'karawanken', 8, grade='dark', kb=dict(z0=1.0, z1=1.2)))
    add(M(B(148), B(149), mg_laser))
    x = split(B(149), B(150), 2)
    add(V(x[0], x[1], 'gnss', 2, grade='none'))
    add(M(x[1], B(150), mg_gps))
    add(V(B(150), B(151), 'shuttleE', 50, grade='dark', kb=dict(z0=1.0, z1=1.1)))
    add(M(B(151), B(152), mg_error))
    add(Ph(B(152), B(153), 'service_mid', grade='dark', kb=dict(z0=1.0, z1=1.18, x0=0.5, x1=0.55)))
    add(M(B(153), B(154), mg_probe))
    add(M(B(154), B(155), mg_breakthrough))
    add(M(B(155), B(158), mg_names(Lt(157, B(155)))))
    add(Ph(B(158), B(160), 'service_mid', grade='doc', kb=dict(z0=1.35, z1=1.12, x0=0.82, x1=0.6, y0=0.35, y1=0.4),
           overlays=[loc_tag('THE MEETING POINT', 'UK–FRANCE BORDER · UNDER THE SEA', 0.3)]))
    add(M(B(160), B(161), mg_iceage))
    add(M(B(161), B(163), mg_accuracy))
    add(Ph(B(163), B(165), 'modis2', grade='doc', kb=dict(z0=1.25, z1=1.0),
           overlays=[callout('0.5 M', 'ACROSS MORE THAN 30 KM OF ROCK', 0.2, 'left', ORANGE)]))
    add(Ph(B(165), B(166), 'tgv_portal', grade='warm', kb=dict(z0=1.0, z1=1.1)))
    # ---------------- CH8 buried giants ----------------
    add(Ph(B(166), B(167), 'tbm_exhibit', grade='doc', kb=dict(z0=1.0, z1=1.12), overlays=[chapter_card(8, 'BURIED GIANTS', 0.1, 3.0)], trans='fade'))
    add(V(B(167), B(168), 'tbm_saigon', 44, grade='doc', overlays=[loc_tag('FRENCH SIDE', 'MACHINES DISMANTLED & REMOVED', 0.4)]))
    add(V(B(168), B(169), 'tbm_wheel', 2, grade='doc'))
    add(M(B(169), B(170), mg_buried))
    add(Ph(B(170), B(172), 'tbm_exhibit', grade='dark', kb=dict(z0=1.3, z1=1.15, x0=0.62, x1=0.6), overlays=[caption('BURIED FOREVER', 0.2, 44)]))
    add(V(B(172), B(173), 'shuttleB', 4, grade='dark', kb=dict(z0=1.0, z1=1.12)))
    add(Ph(B(173), B(175), 'cliffs9', grade='doc', kb=dict(z0=1.3, z1=1.1, x0=0.4, x1=0.5),
           overlays=[callout('MILLIONS', 'OF CUBIC METRES OF CHALK', 2.4, 'left', ORANGE)]))
    add(M(B(175), B(176), mg_samphire))
    x = split(B(176), B(177), 2)
    add(Ph(x[0], x[1], 'samphire', grade='warm', kb=dict(z0=1.0, z1=1.1), overlays=[loc_tag('SAMPHIRE HOE', 'NATURE PARK · DOVER', 0.2)]))
    add(Ph(x[1], x[2], 'samphire2', grade='warm', kb=dict(z0=1.1, z1=1.0)))
    # ---------------- CH9 making it safe ----------------
    add(V(B(177), B(179), 'shuttleD', 30, grade='doc', overlays=[chapter_card(9, 'MAKING IT SAFE', 0.1, 3.6)], trans='fade'))
    add(Ph(B(179), B(180), 'portal_coq', grade='doc', kb=dict(z0=1.12, z1=1.0)))
    add(V(B(180), B(181), 'shuttleE', 15, grade='doc', kb=dict(z0=1.0, z1=1.1), overlays=[list_overlay(
        [('RAIL TRACKS', 0.6), ('SIGNALLING', 1.8), ('POWER LINES', 3.0), ('DRAINAGE PUMPS', 4.4), ('COOLING SYSTEMS', 5.8)])]))
    add(V(B(181), B(182), 'es_comfort', 30, grade='doc'))
    add(M(B(182), B(185), mg_heat(Lt(184, B(182)))))
    add(V(B(185), B(186), 'es_speed1', 8, grade='doc'))
    add(M(B(186), B(187), mg_piston(99)))
    add(V(B(187), B(188), 'es_comfort', 14, grade='doc'))
    add(M(B(188), B(189), mg_piston(0.3)))
    add(V(B(189), B(190), 'shuttleC', 4, grade='doc'))
    add(M(B(190), B(192), mg_pressure(Lt(191, B(190)))))
    x = split(B(192), B(194), 2)
    add(V(x[0], x[1], 'shuttleC', 18, grade='dark'))
    add(V(x[1], x[2], 'shuttleD', 12, grade='dark'))
    add(Ph(B(194), B(195), 'service_mid', grade='cold', kb=dict(z0=1.12, z1=1.25, x0=0.5, x1=0.45),
           overlays=[loc_tag('SERVICE TUNNEL', 'THE ESCAPE ROUTE', 0.4)]))
    # ---------------- CH10 open at last ----------------
    add(Ph(B(195), B(196), 'portal_coq', grade='warm', kb=dict(z0=1.0, z1=1.12, x0=0.6, x1=0.5),
           overlays=[chapter_card(10, 'OPEN AT LAST', 0.1, 3.4)], trans='fade'))
    add(M(B(196), B(199), mg_opening_map(Lt(197, B(196)), Lt(198, B(196)))))
    add(V(B(199), B(200), 'es_speed2', 20, grade='warm'))
    add(M(B(200), B(202), mg_numbers(Lt(201, B(200)))))
    add(M(B(202), B(204), mg_cost))
    x = split(B(204), B(206), 2)
    add(Ph(x[0], x[1], 'terminal_hill', grade='cold', kb=dict(z0=1.1, z1=1.0)))
    add(Ph(x[1], x[2], 'contractor_train', grade='cold', kb=dict(z0=1.0, z1=1.1)))
    add(V(B(206), B(207), 'es_speed2', 12, grade='warm'))
    x = split(B(207), B(208), 2)
    add(V(x[0], x[1], 'shuttleA', 2, grade='warm', kb=dict(z0=1.55, z1=1.6, x0=0.5, x1=0.5, y0=0.0, y1=0.0), overlays=[callout('MILLIONS', 'OF PASSENGERS, CARS & TRUCKS EVERY YEAR', 0.3, 'left', ORANGE)]))
    add(Ph(x[1], x[2], 'terminal_hill', grade='warm', kb=dict(z0=1.0, z1=1.1)))
    add(V(B(208), B(209), 'es_comfort', 2, grade='warm', overlays=[loc_tag('EUROSTAR', 'LONDON · PARIS · BRUSSELS', 0.3)]))
    add(Ph(B(209), B(210), 'shuttle_photo', grade='warm', kb=dict(z0=1.12, z1=1.0), overlays=[callout('35 MIN', 'BY SHUTTLE, ENGLAND TO FRANCE', 0.3, 'left', ORANGE)]))
    add(Ph(B(210), B(211), 'tgv_portal', grade='warm', kb=dict(z0=1.15, z1=1.0), overlays=[big_statement(
        [('1996 · AMERICAN SOCIETY OF CIVIL ENGINEERS', 0.0, 28, ORANGE), ('ONE OF THE SEVEN WONDERS', 1.2, 110, WHITE), ('OF THE MODERN WORLD', 1.8, 110, WHITE)], 2.6)]))
    # ---------------- CH11 outro ----------------
    add(M(B(211), B(214), mg_date, trans='fade'))
    add(M(B(214), B(215), mg_light))
    w = [B(215), 940.0, 940.95, 941.9, 943.35, B(216)]
    add(Ph(w[0], w[1], 'site1991', grade='archive', kb=dict(z0=1.0, z1=1.05)))
    add(Ph(w[1], w[2], 'trafalgar', grade='archive', kb=dict(z0=1.1, z1=1.15), overlays=[word_caption('WAR')]))
    add(Ph(w[2], w[3], 'dover_castle', grade='archive', kb=dict(z0=1.1, z1=1.15), overlays=[word_caption('FEAR')]))
    add(Ph(w[3], w[4], 'thatcher', mode='fit', grade='archive', kb=dict(z0=1.0, z1=1.04), overlays=[word_caption('POLITICS')]))
    add(Ph(w[4], w[5], 'exhibit1989', grade='archive', kb=dict(z0=1.1, z1=1.15), overlays=[word_caption('MONEY', color=RED)]))
    add(Ph(B(216), B(217), 'dover1882b', mode='fit', grade='archive', kb=dict(z0=1.0, z1=1.06)))
    add(Ph(B(217), B(218), 'tbm_exhibit', grade='doc', kb=dict(z0=1.12, z1=1.0)))
    w = [B(218), 957.1, 958.5, 960.45, B(219)]
    add(V(w[0], w[1], 'storm', 14, grade='cold'))
    add(V(w[1], w[2], 'tbm_camp', 9, grade='dark'))
    add(Ph(w[2], w[3], 'contractor_train', grade='cold', kb=dict(z0=1.0, z1=1.08)))
    add(Ph(w[3], w[4], 'modis', grade='doc', kb=dict(z0=1.0, z1=1.1)))
    add(Ph(B(219), B(220), 'cliffs_ferry', grade='warm', kb=dict(z0=1.0, z1=1.06)))
    add(M(B(220), B(222), mg_quote))
    add(M(B(222), B(225), mg_teaser(Lt(223, B(222)), Lt(224, B(222)))))
    add(V(B(225), VO_END + 0.9, 'es_speed1', 3, grade='warm', overlays=[big_statement([('SUBSCRIBE', 0.0, 150, WHITE), ('FOR MORE IMPOSSIBLE PROJECTS', 0.6, 30, ORANGE)], 0.3, 0.4)]))
    add(M(VO_END + 0.9, END, mg_endscreen, trans='fade'))
    return sh

SHOTS = build()

if __name__ == '__main__':
    tot = {'video': 0, 'photo': 0, 'mg': 0}
    for s in SHOTS: tot[s.kind] += s.dur
    T = sum(tot.values())
    print({k: f'{v:.0f}s {v / T * 100:.0f}%' for k, v in tot.items()}, 'total', round(T, 1))
    prev = 0
    for s in SHOTS:
        if abs(s.start - prev) > 0.01: print('GAP/OVERLAP at', prev, s.start)
        prev = s.end
    print('shots', len(SHOTS), 'max', max(s.dur for s in SHOTS), 'min', min(s.dur for s in SHOTS))
    missing = sorted({s.src for s in SHOTS if s.src and s.src.endswith('.missing')})
    print('missing', missing)
