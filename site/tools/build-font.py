"""Draw "Zata Display", the site's headline typeface, and save it as WOFF2.

No free font is as narrow and heavy as the reference headlines, so the capitals
are drawn here from scratch: straight stems, squared-off bowls, hairline
counters. Being ours, the file is self-hosted and carries no third-party licence.

Usage:  python site/tools/build-font.py <out.woff2>      (needs fonttools, brotli)

Coordinates: 1000 units per em, capitals CAP high. Every glyph is a list of
closed contours; a contour is a list of points (x, y) or (x, y, r), where r
rounds that corner. Counters are drawn clockwise, outlines counter-clockwise:
`glyph()` fixes the direction, so each shape only says whether it is a hole.
"""
import sys

from fontTools.fontBuilder import FontBuilder
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.ttGlyphPen import TTGlyphPen

CAP = 720      # capital height
S = 116        # vertical stem
H = 112        # horizontal stroke
W = 268        # width of a round or square letter
SB = 9         # side bearing
OV = 8         # overshoot of round letters
K = 0.60       # corner tension: above .5523 the bowls get squarer

glyphs, widths = {}, {}


def signed_area(pts):
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1])) / 2


def draw(pen, pts, hole):
    if (signed_area(pts) > 0) == hole:
        pts = pts[::-1]
    # TrueType wants outlines clockwise; mirror of the PostScript rule.
    pts = pts[::-1]
    n, segs = len(pts), []
    for i, p in enumerate(pts):
        x, y, r = (*p, 0)[:3]
        if not r:
            segs.append(('p', (x, y)))
            continue
        rx, ry = r if isinstance(r, tuple) else (r, r)
        ends = []
        for q in (pts[i - 1], pts[(i + 1) % n]):
            dx, dy = q[0] - x, q[1] - y
            d = (dx * dx + dy * dy) ** 0.5
            ux, uy = dx / d, dy / d
            reach = min(d, rx * abs(ux) + ry * abs(uy))
            ends.append((x + ux * reach, y + uy * reach))
        a, b = ends
        c1 = (a[0] + (x - a[0]) * K, a[1] + (y - a[1]) * K)
        c2 = (b[0] + (x - b[0]) * K, b[1] + (y - b[1]) * K)
        segs.append(('c', a, c1, c2, b))
    first = segs[0]
    pen.moveTo(first[1] if first[0] == 'p' else first[4])
    for s in segs[1:]:
        if s[0] == 'p':
            pen.lineTo(s[1])
        else:
            pen.lineTo(s[1])
            pen.curveTo(*s[2:])
    if first[0] == 'c':
        pen.lineTo(first[1])
        pen.curveTo(*first[2:])
    pen.closePath()


def glyph(name, width, *shapes):
    """shapes: contours; wrap a counter in hole(...)."""
    tt = TTGlyphPen(None)
    pen = Cu2QuPen(tt, 0.6)
    for sh in shapes:
        is_hole = isinstance(sh, tuple)
        pts = [(p[0] + SB, *p[1:]) for p in (sh[0] if is_hole else sh)]
        draw(pen, pts, is_hole)
    glyphs[name] = tt.glyph()
    widths[name] = (round(width + 2 * SB), 0)


def hole(pts):
    return (pts,)


def box(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def rbox(x0, y0, x1, y1, r):
    return [(x0, y0, r), (x1, y0, r), (x1, y1, r), (x0, y1, r)]


R = (128, 168)          # outer bowl corner
IN = (W - 2 * S) / 2    # half the width of a counter: its ends are semicircular
INR = (IN, 46)


def counter(y0, y1, x0=S, x1=W - S):
    return hole(rbox(x0, y0, x1, y1, ((x1 - x0) / 2, 40)))


def accent_grave(cx):
    return [(cx - 92, CAP + 152), (cx + 14, CAP + 152), (cx + 64, CAP + 30), (cx - 12, CAP + 30)]


def accent_acute(cx):
    return [(cx + 92, CAP + 152), (cx - 14, CAP + 152), (cx - 64, CAP + 30), (cx + 12, CAP + 30)]


# ── Letters ───────────────────────────────────────────────────────────────
A = [
    [(0, 0), (S - 4, 0), (S + 12, 128), (286 - S - 12, 128), (286 - S + 4, 0), (286, 0), (205, CAP), (81, CAP)],
    hole([(124, 224), (162, 224), (146, 552), (140, 552)]),
]
glyph('A', 286, *A)
glyph('Agrave', 286, *A, accent_grave(143))
glyph('B', W, [(0, 0), (W, 0, (116, 130)), (W, 382, (70, 60)), (W - 26, 372, 12), (W - 6, 392, (60, 60)), (W - 6, CAP, (112, 130)), (0, CAP)],
      counter(H - 8, 318), counter(424, CAP - H + 8, S, W - S - 4))
glyph('C', W, [(0, -OV, R), (W, -OV, R), (W, 268), (W - S, 268), (W - S, 96, INR), (S, 96, INR),
               (S, CAP - 96, INR), (W - S, CAP - 96, INR), (W - S, 462), (W, 462), (W, CAP + OV, R), (0, CAP + OV, R)])
glyph('D', W, [(0, 0), (W, 0, R), (W, CAP, R), (0, CAP)], counter(H - 12, CAP - H + 12))
E = [[(0, 0), (212, 0), (212, H), (S, H), (S, 310), (196, 310), (196, 310 + H - 6), (S, 310 + H - 6), (S, CAP - H), (212, CAP - H), (212, CAP), (0, CAP)]]
glyph('E', 212, *E)
glyph('Egrave', 212, *E, accent_grave(106))
glyph('Eacute', 212, *E, accent_acute(106))
glyph('F', 206, [(0, 0), (S, 0), (S, 296), (190, 296), (190, 296 + H - 4), (S, 296 + H - 4), (S, CAP - H), (206, CAP - H), (206, CAP), (0, CAP)])
glyph('G', W, [(0, -OV, R), (W - S + 18, -OV, (90, 120)), (W - S + 24, 60), (W - 84, 0), (W, 0), (W, 372), (W / 2 - 4, 372), (W / 2 - 4, 282),
               (W - S, 282), (W - S, 96, INR), (S, 96, INR), (S, CAP - 96, INR), (W - S, CAP - 96, INR), (W - S, 484), (W, 484), (W, CAP + OV, R), (0, CAP + OV, R)])
glyph('H', W, [(0, 0), (S, 0), (S, 300), (W - S, 300), (W - S, 0), (W, 0), (W, CAP), (W - S, CAP), (W - S, 420), (S, 420), (S, CAP), (0, CAP)])
glyph('I', S, box(0, 0, S, CAP))
glyph('Igrave', S, box(0, 0, S, CAP), accent_grave(S / 2))
glyph('J', 200, [(0, -OV + 6, (80, 90)), (200, -OV + 6, (116, 150)), (200, CAP), (200 - S, CAP), (200 - S, 108, (34, 30)), (0, 108)])
glyph('K', 280, [(0, 0), (S, 0), (S, 236), (139, 292), (166, 0), (280, 0), (228, 420), (276, CAP), (166, CAP), (S, 430), (S, CAP), (0, CAP)])
glyph('L', 200, [(0, 0), (200, 0), (200, H + 4), (S, H + 4), (S, CAP), (0, CAP)])
glyph('M', 352, [(0, 0), (102, 0), (102, 470), (146, 0), (206, 0), (250, 470), (250, 0), (352, 0), (352, CAP), (214, CAP), (176, 330), (138, CAP), (0, CAP)])
glyph('N', 274, [(0, 0), (104, 0), (104, 392), (166, 0), (274, 0), (274, CAP), (170, CAP), (170, 344), (112, CAP), (0, CAP)])
O = [[(0, -OV, R), (W, -OV, R), (W, CAP + OV, R), (0, CAP + OV, R)], counter(88, CAP - 88)]
glyph('O', W, *O)
glyph('Ograve', W, *O, accent_grave(W / 2))
glyph('P', W, [(0, 0), (S, 0), (S, 268), (W, 268, (124, 150)), (W, CAP, (124, 150)), (0, CAP)], counter(364, CAP - H + 8))
glyph('Q', W, *O, [(W - S + 2, 84), (W - 22, 84), (W + 22, -60), (W - 74, -60)])
glyph('R', W, [(0, 0), (S, 0), (S, 290), (W - S, 290, (IN, 40)), (W - S, 0), (W, 0), (W, 340, (54, 60)), (W - 30, 344, 12), (W, 354, (50, 60)), (W, CAP, (124, 140)), (0, CAP)],
      counter(388, CAP - H + 8))
glyph('S', W, [(0, -OV, R), (W, -OV, R), (W, 366, (96, 150)), (S, 548, (30, 96)), (S, CAP - 92, INR), (W - S, CAP - 92, INR), (W - S, 500), (W, 500),
               (W, CAP + OV, R), (0, CAP + OV, R), (0, 380, (96, 160)), (W - S, 196, (30, 96)), (W - S, 92, INR), (S, 92, INR), (S, 232), (0, 232)])
glyph('T', 232, [(58, 0), (58 + S, 0), (58 + S, CAP - H), (232, CAP - H), (232, CAP), (0, CAP), (0, CAP - H), (58, CAP - H)])
U = [[(0, -OV, R), (W, -OV, R), (W, CAP), (W - S, CAP), (W - S, 96, INR), (S, 96, INR), (S, CAP), (0, CAP)]]
glyph('U', W, *U)
glyph('Ugrave', W, *U, accent_grave(W / 2))
glyph('V', 282, [(80, 0), (202, 0), (282, CAP), (170, CAP), (141, 214), (112, CAP), (0, CAP)])
glyph('W', 412, [(62, 0), (172, 0), (206, 400), (240, 0), (350, 0), (412, CAP), (304, CAP), (290, 262), (252, CAP), (160, CAP), (122, 262), (108, CAP), (0, CAP)])
glyph('X', 286, [(0, 0), (112, 0), (143, 212), (174, 0), (286, 0), (214, 364), (282, CAP), (172, CAP), (143, 522), (114, CAP), (4, CAP), (72, 364)])
glyph('Y', 280, [(82, 0), (198, 0), (198, 262), (280, CAP), (170, CAP), (140, 452), (110, CAP), (0, CAP), (82, 262)])
glyph('Z', 226, [(0, 0), (226, 0), (226, H), (116, H), (222, CAP - 100), (222, CAP), (8, CAP), (8, CAP - H), (106, CAP - H), (0, 100)])

# ── Figures ───────────────────────────────────────────────────────────────
D = 252
glyph('zero', D, [(0, -OV, R), (D, -OV, R), (D, CAP + OV, R), (0, CAP + OV, R)], hole(rbox(S - 4, 88, D - S + 4, CAP - 88, ((D - 2 * S + 8) / 2, 40))))
glyph('one', 168, [(52, 0), (168, 0), (168, CAP), (74, CAP), (0, 606), (0, 510), (52, 546)])
glyph('two', 240, [(0, 0), (240, 0), (240, H), (126, H), (240, 400, (40, 90)), (240, CAP + OV, (120, 160)), (0, CAP + OV, (120, 160)), (0, 488), (110, 488), (110, CAP - 92, (14, 40)), (132, CAP - 92, (14, 40)), (132, 420), (0, 96)])
glyph('three', 246, [(0, -OV, (120, 160)), (246, -OV, (120, 160)), (246, 366, (60, 60)), (220, 374, 10), (242, 384, (60, 60)), (242, CAP + OV, (120, 160)), (0, CAP + OV, (120, 160)), (0, 516), (112, 516), (112, CAP - 92, (12, 40)), (134, CAP - 92, (12, 40)),
                       (134, 428, (14, 30)), (84, 428), (84, 326), (134, 326, (14, 30)), (134, 92, (12, 40)), (112, 92, (12, 40)), (112, 212), (0, 212)])
glyph('four', 262, [(122, 0), (228, 0), (228, 124), (262, 124), (262, 228), (228, 228), (228, CAP), (96, CAP), (0, 236), (0, 124), (122, 124)], hole([(88, 228), (126, 228), (126, 500)]))
glyph('five', 244, [(0, -OV, (120, 160)), (244, -OV, (120, 160)), (244, 452, (90, 120)), (112, 452, (30, 40)), (112, CAP - H), (234, CAP - H), (234, CAP), (10, CAP), (10, 320), (112, 320), (112, 362, (12, 30)), (132, 362, (12, 30)), (132, 92, (12, 40)), (112, 92, (12, 40)), (112, 208), (0, 208)])
glyph('six', D, [(0, -OV, R), (D, -OV, R), (D, 438, (110, 130)), (S - 4, 438, (30, 40)), (S - 4, CAP - 92, (14, 40)), (D - S + 4, CAP - 92, (14, 40)), (D - S + 4, 528), (D, 528), (D, CAP + OV, R), (0, CAP + OV, R)], hole(rbox(S - 4, 88, D - S + 4, 346, (14, 40))))
glyph('seven', 222, [(30, 0), (148, 0), (222, 596), (222, CAP), (0, CAP), (0, CAP - H), (106, CAP - H)])
glyph('eight', D, [(0, -OV, (120, 150)), (D, -OV, (120, 150)), (D, 366, (60, 60)), (D - 24, 374, 10), (D - 6, 384, (60, 60)), (D - 6, CAP + OV, (116, 150)), (6, CAP + OV, (116, 150)), (6, 384, (60, 60)), (24, 374, 10), (0, 366, (60, 60))],
      hole(rbox(S - 4, 88, D - S + 4, 318, (14, 40))), hole(rbox(S - 2, 426, D - S + 2, CAP - 88, (12, 36))))
glyph('nine', D, [(0, CAP + OV, R), (D, CAP + OV, R), (D, -OV, R), (0, -OV, R), (0, 192), (S - 4, 192), (S - 4, 92, (14, 40)), (D - S + 4, 92, (14, 40)), (D - S + 4, 282, (30, 40)), (0, 282, (110, 130))], hole(rbox(S - 4, 374, D - S + 4, CAP - 88, (14, 40))))

# ── Punctuation ───────────────────────────────────────────────────────────
DOT = 112
glyph('space', 60)
glyph('period', DOT, box(0, 0, DOT, 116))
glyph('comma', DOT, [(0, 0), (30, 0), (12, -92), (78, -92), (DOT, 12), (DOT, 116), (0, 116)])
glyph('colon', DOT, box(0, 0, DOT, 116), box(0, 330, DOT, 446))
glyph('exclam', 128, box(8, 0, 120, 116), [(16, 178), (112, 178), (128, CAP), (0, CAP)])
glyph('question', 240, box(56, 0, 168, 116), [(60, 178), (164, 178), (164, 262, (20, 40)), (240, 420, (60, 110)), (240, CAP + OV, (120, 160)), (0, CAP + OV, (120, 160)), (0, 486), (110, 486), (110, CAP - 92, (14, 40)), (130, CAP - 92, (14, 40)), (130, 430, (14, 60)), (60, 310, (40, 70))])
glyph('quoteright', 100, [(0, 470), (44, 470), (100, 610), (100, CAP), (0, CAP)])
glyph('quotesingle', 100, [(14, 480), (86, 480), (100, CAP), (0, CAP)])
glyph('hyphen', 138, box(0, 292, 138, 400))
glyph('endash', 230, box(0, 292, 230, 400))
glyph('plus', 236, [(66, 220), (170, 220), (170, 308), (236, 308), (236, 408), (170, 408), (170, 498), (66, 498), (66, 408), (0, 408), (0, 308), (66, 308)])
glyph('slash', 230, [(0, -40), (100, -40), (230, CAP + 40), (130, CAP + 40)])
glyph('degree', 150, rbox(0, 470, 150, CAP, (75, 110)), hole(rbox(56, 550, 94, 640, (19, 30))))
glyph('ampersand', 300, [(0, -OV, (110, 130)), (190, -OV, (60, 40)), (206, 40), (216, 0), (300, 0), (268, 200), (292, 330), (200, 330), (190, 290), (170, 380), (232, 470, (40, 60)), (232, CAP + OV, (100, 120)), (30, CAP + OV, (100, 120)), (30, 470, (30, 60)), (54, 400), (0, 330, (40, 80))],
      hole([(108, 92, 20), (150, 92, 20), (168, 150), (118, 300), (102, 250)]), hole(rbox(118, 500, 146, 640, (14, 30))))

cmap = {
    ' ': 'space', '.': 'period', ',': 'comma', ':': 'colon', '!': 'exclam', '?': 'question', '’': 'quoteright', "'": 'quotesingle',
    '-': 'hyphen', '–': 'endash', '+': 'plus', '/': 'slash', '°': 'degree', '&': 'ampersand',
    'À': 'Agrave', 'È': 'Egrave', 'É': 'Eacute', 'Ì': 'Igrave', 'Ò': 'Ograve', 'Ù': 'Ugrave',
    **{str(i): n for i, n in enumerate('zero one two three four five six seven eight nine'.split())},
    **{c: c for c in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'},
}
cmap = {ord(k): v for k, v in cmap.items()}
cmap.update({ord(chr(k).lower()): v for k, v in list(cmap.items()) if chr(k).lower() != chr(k)})
cmap[0xA0] = 'space'

# Diagonals would leave holes between letters this tight: kern them.
KERN = {
    'A T': -44, 'T A': -44, 'A V': -40, 'V A': -40, 'A Y': -44, 'Y A': -44, 'A W': -26, 'W A': -26, 'L T': -56, 'L Y': -56, 'L V': -48, 'L W': -30,
    'Z A': -6, 'P A': -38, 'F A': -34, 'R T': -6, 'T O': -6, 'O T': -6, 'A quoteright': -40, 'L quoteright': -50, 'quoteright A': -44,
    'hyphen Z': -2, 'Z hyphen': -4, 'hyphen T': -36, 'T hyphen': -36, 'A exclam': -10, 'T period': -44, 'T comma': -44, 'P period': -50,
    'F period': -44, 'V period': -40, 'Y period': -44, 'T E': 0, 'O A': -8, 'A O': -8, 'L A': 6, 'R A': -2, 'K O': -10, 'E T': -4, 'space T': -10, 'A space': -10,
    'space A': -10, 'T space': -10, 'one one': -4, 'L hyphen': -30,
}
fea = 'feature kern {\n' + ''.join(f'  pos {k} {v};\n' for k, v in KERN.items()) + '} kern;\n'

tt = TTGlyphPen(None)
tt.moveTo((20, 0)); tt.lineTo((20, CAP)); tt.lineTo((200, CAP)); tt.lineTo((200, 0)); tt.closePath()
glyphs['.notdef'] = tt.glyph()
widths['.notdef'] = (220, 20)
order = ['.notdef'] + [g for g in glyphs if g != '.notdef']

fb = FontBuilder(1000, isTTF=True)
fb.setupGlyphOrder(order)
fb.setupCharacterMap(cmap)
fb.setupGlyf(glyphs)
fb.setupHorizontalMetrics({g: (widths[g][0], getattr(fb.font['glyf'][g], 'xMin', 0) or 0) for g in order})
fb.setupHorizontalHeader(ascent=860, descent=-140)
fb.setupNameTable({'familyName': 'Zata Display', 'styleName': 'Regular', 'copyright': 'Quiz-Zata!', 'fullName': 'Zata Display', 'psName': 'ZataDisplay-Regular'})
fb.setupOS2(version=4, sTypoAscender=860, sTypoDescender=-140, sTypoLineGap=0, usWinAscent=900, usWinDescent=160, sCapHeight=CAP, sxHeight=CAP, usWeightClass=800, fsSelection=0x40 | 0x80)
fb.setupPost()
fb.addOpenTypeFeatures(fea)
fb.font.flavor = 'woff2'
fb.save(sys.argv[1])
print('saved', sys.argv[1], len(order), 'glyphs')
