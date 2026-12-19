"""Draw the stickers and card illustrations of the showcase page.

Usage, from the repository root:  python site/tools/build-art.py

- Stickers go into index.html and 404.html as one hidden sprite, between the
  `art:start` and `art:end` comments: inline, because CSS animates them and
  cannot reach inside an external file.
- Still pictures go to site/img/*.svg and are used as plain images.
"""
import math
import re
import math

INK = '#000'
MINT, YELLOW, EMBER, BLUE, LAV, VIOLET, GRAY, WHITE = (
    '#55db9c', '#ffd731', '#fb4903', '#4da2ff', '#e9ccff', '#5c4ade', '#cccccc', '#ffffff')
PALE = {'mint': '#cdf3e0', 'lav': '#f6ebff', 'blue': '#cbe2ff', 'yellow': '#ffe892', 'ember': '#ff9a6b'}

# The mark: the speech bubble of the Quiz-Zata! logo with its Z cut out.
MARK = ('M50 7C77 7 95 23 95 46C95 69 77 84 50 84C45 84 40 83.500 35 82.500L12 96L18 73'
        'C10 66 5 57 5 46C5 23 23 7 50 7Z'
        'M37 24L34.500 36.500L51 36.500L29.500 56L27 69L67 69L69.500 56.500L50 56.500L73 36L75.500 24Z')


def mark(x, y, size, color=INK, extra=''):
    k = size / 100
    return (f'<path d="{MARK}" fill="{color}" fill-rule="evenodd" '
            f'transform="translate({x} {y}) {extra}scale({k:.4g}) translate(-50 -47)"/>')


def coin(fill, shaded=False, face='mark', stars=False):
    """A thick coin seen from above, 140x140, tilted by 14 degrees."""
    side = f'M8 58V73A62 54 0 0 0 132 73V58A62 54 0 0 1 8 58Z'
    out = [f'<g transform="rotate(14 70 66)" stroke="{INK}" stroke-width="2.2" stroke-linejoin="round">']
    out.append(f'<path d="{side}" fill="{INK if shaded else fill}"/>')
    if shaded:
        out.append(f'<path d="M8 58V73A62 54 0 0 0 36 118V103A62 54 0 0 1 8 58Z" fill="{fill}"/>')
    out.append(f'<ellipse cx="70" cy="58" rx="62" ry="54" fill="{fill}"/>')
    if face == 'mark':
        out.append(f'<ellipse cx="70" cy="58" rx="54" ry="46.500" fill="none" stroke-width="3.6"/>')
        out.append(f'<path d="M12 69A62 54 0 0 0 128 69" fill="none"/>' if not shaded else '')
        out.append('</g>')
        out.append(mark(71, 58, 60, extra='rotate(8) scale(1.04 .9) '))
        if stars:
            out.append(star(12, 44, 1.1, 'star star--b') + star(54, 112, .9, 'star star--c') + star(130, 74, .9, 'star star--d') + star(120, 24, 1.1, 'star star--a'))
    else:
        out.append('</g>')
    return ''.join(out)


def eyes():
    return (f'<g stroke="{INK}" stroke-width="2.2"><path d="M36 74C48 92 88 98 106 70" fill="none" stroke-linecap="round" stroke-width="2.6"/>'
            f'<ellipse cx="59" cy="52" rx="17" ry="14.500" fill="{WHITE}" transform="rotate(8 59 52)"/>'
            f'<ellipse cx="83" cy="46" rx="17" ry="14.500" fill="{WHITE}" transform="rotate(8 83 46)"/></g>'
            f'<g class="pupils" fill="{INK}"><ellipse cx="64" cy="50" rx="10" ry="12" transform="rotate(-24 64 50)"/>'
            f'<ellipse cx="88" cy="44" rx="10" ry="12" transform="rotate(-24 88 44)"/></g>')


STAR = 'M0-15C2-4 4-2 15 0C4 2 2 4 0 15C-2 4-4 2-15 0C-4-2-2-4 0-15Z'


def star(x, y, k=1, cls='star'):
    return (f'<g transform="translate({x} {y}) rotate(14) scale({k})"><path class="{cls}" d="{STAR}" fill="{WHITE}" '
            f'stroke="{INK}" stroke-width="2" stroke-linejoin="round"/></g>')


def rocket():
    """Upright in a 150x190 box; the page tilts it."""
    body = 'M75 10C99 30 111 60 108 94L102 128H48L42 94C39 60 51 30 75 10Z'
    s = f'<g stroke="{INK}" stroke-width="2.4" stroke-linejoin="round" stroke-linecap="round">'
    s += f'<path class="flame" d="M58 134C50 152 60 170 75 184C90 170 100 152 92 134Z" fill="{LAV}"/>'
    s += f'<path class="flame flame--in" d="M66 134C62 146 67 156 75 163C83 156 88 146 84 134Z" fill="{YELLOW}"/>'
    s += f'<path d="M54 126H96L91 140H59Z" fill="{GRAY}"/>'
    # fins: the outer face, then the thin edge that gives them thickness
    s += f'<path d="M42 82C18 94 4 120 8 158L18 164C24 146 34 134 50 128Z" fill="{EMBER}"/>'
    s += f'<path d="M8 158L18 164C22 150 29 141 40 133L34 128C20 134 11 144 8 158Z" fill="{EMBER}"/>'
    s += f'<path d="M108 82C132 94 146 120 142 158L132 164C126 146 116 134 100 128Z" fill="{EMBER}"/>'
    s += f'<path d="M142 158L132 164C128 150 121 141 110 133L116 128C130 134 139 144 142 158Z" fill="{EMBER}"/>'
    s += f'<path d="{body}" transform="translate(-8 5)" fill="{WHITE}"/>'
    s += f'<path d="{body}" fill="{WHITE}"/>'
    s += f'<path d="M75 10C88 21 98 35 103.500 51C84 43 66 43 46.500 51C52 35 62 21 75 10Z" fill="{EMBER}"/>'
    s += f'<ellipse cx="75" cy="74" rx="18" ry="17" fill="{WHITE}"/><ellipse cx="75" cy="73" rx="13" ry="12" fill="{BLUE}"/>'
    s += f'<path d="M45 106C64 112 86 112 105 106" fill="none"/>'
    return s + '</g>'


def deck():
    """The box of question cards: violet case, thick black base, two cards out."""
    s = f'<g stroke="{INK}" stroke-width="2.4" stroke-linejoin="round" stroke-linecap="round">'
    s += f'<g class="cards"><path d="M16 50L58 14C63 10 70 11 74 16L104 52L40 96Z" fill="{WHITE}"/>'
    s += f'<path d="M24 54L84 14C89 11 95 12 98 17L122 60L44 92Z" fill="{MINT}"/></g>'
    # base (thickness) and case
    s += f'<path d="M11 66C7 70 6 75 8 80L28 124C31 131 38 134 45 131L136 96C142 94 145 88 144 82L142 70L40 112Z" fill="{INK}"/>'
    s += f'<path d="M14 54L104 22C111 19.500 118 22 121 29L141 70C144 77 141 84 134 87L48 119C41 122 34 119 31 112L9 68C6 62 8 56 14 54Z" fill="{VIOLET}"/>'
    s += f'<path d="M20 64L40 106C41 109 43 111 46 111" fill="none"/></g>'
    s += mark(80, 69, 46, YELLOW, 'rotate(-19) skewX(-4) ')
    return s


def seal():
    def flower(dx=0.0, dy=0.0):
        n, rx, ry = 9, 50, 41
        pts = [(75 + dx + rx * math.cos(2 * math.pi * i / n - 1.3), 62 + dy + ry * math.sin(2 * math.pi * i / n - 1.3)) for i in range(n)]
        d = f'M{pts[0][0]:.1f} {pts[0][1]:.1f}' + ''.join(f'A18.500 17 0 0 1 {x:.1f} {y:.1f}' for x, y in pts[1:] + pts[:1])
        return d + 'Z'
    s = f'<g transform="rotate(10 75 65)" stroke="{INK}" stroke-width="2.4" stroke-linejoin="round" stroke-linecap="round">'
    s += f'<path d="{flower(-3, 14)}" fill="{MINT}"/><path d="{flower()}" fill="{MINT}"/>'
    check = 'M50 68L60 56L71 68L94 36L108 45L74 88Z'
    s += f'<path d="{check}" transform="translate(-3 4)" fill="{INK}"/><path d="{check}" fill="{WHITE}"/></g>'
    return s


def bands(kind):
    """Pale curved bands behind every card illustration, 540x540."""
    c = PALE[kind]
    if kind == 'mint':
        return (f'<path d="M0 52L540 336V388L0 106Z" fill="{c}"/><path d="M0 326L112 540H0Z" fill="{c}"/>'
                f'<path d="M24 0H146C136 30 60 30 24 0Z" fill="{c}"/><path d="M350 540L402 480C440 436 500 440 540 486V540Z" fill="{c}"/>'
                '')
    if kind == 'lav':
        return (f'<path d="M0 60L540 300V372L0 128Z" fill="{c}"/><path d="M0 300L108 540H0Z" fill="{c}"/>'
                f'<path d="M350 540L404 474C440 428 506 432 540 474V540Z" fill="{c}"/><path d="M420 0C430 60 480 110 540 130V0Z" fill="{c}"/>')
    if kind == 'blue':
        return (f'<path d="M146 0H474C520 60 540 120 540 190V270C520 360 470 420 400 420H330V362H420C470 360 486 320 460 286Z" fill="{c}"/>'
                f'<path d="M0 216L190 282V336L0 270Z" fill="{c}"/>')
    return (f'<path d="M0 0H122C126 60 110 106 70 106H0Z" fill="{c}"/><path d="M310 0H540V196Z" fill="{c}"/>'
            f'<path d="M0 138L110 180V234L0 188Z" fill="{c}"/><path d="M0 404L540 196V256L0 470Z" fill="{c}"/>'
            f'<path d="M380 540C400 470 470 440 540 450V540Z" fill="{c}"/>')


def art_coins():
    # x, y, scale, rotation, squash: big and small, every one at its own angle
    spots = [(90, 74, .9, 4, 1), (270, 84, 1.22, -26, 1), (510, 40, 1.46, 8, .96), (10, 196, .96, 16, 1), (322, 262, 1.16, -34, 1),
             (498, 232, .95, 6, 1), (122, 354, 1.6, 4, .96), (452, 378, .82, 18, 1), (304, 460, 1.12, 22, 1), (32, 520, 1.06, 8, 1), (456, 540, .94, 12, 1)]
    out = [f'<rect width="540" height="540" fill="{MINT}"/>', bands('mint')]
    for x, y, k, a, q in spots:
        out.append(f'<use href="#coin-dark" width="140" height="140" transform="translate({x} {y}) rotate({a}) scale({k} {k * q:.3g}) translate(-70 -66)"/>')
    return f'<defs><symbol id="coin-dark" viewBox="0 0 140 140" overflow="visible">{coin(YELLOW, shaded=True)}</symbol></defs>' + ''.join(out)


def pill(x, y, w, h, fill, label='', dot='', letter='', cls=''):
    """One key of the isometric console: black depth, light edge, coloured face."""
    d, r = 28, h / 2 if h < 90 else h * .46
    s = f'<g class="{cls}" stroke="{INK}" stroke-width="5" stroke-linejoin="round">'
    s += f'<rect x="{x - d}" y="{y}" width="{w + d}" height="{h}" rx="{r}" fill="{INK}"/>'
    top = (f'M{x - d + 4} {y + h * .42}C{x - d + 4} {y + h * .14} {x - d + r * .5} {y} {x - d + r} {y}H{x + w - r}L{x + w - r} {y + 3}H{x + r}'
           f'C{x + r * .5} {y + 4} {x} {y + h * .2} {x} {y + h * .5}Z')
    s += f'<path d="{top}" fill="#8fb4ee" stroke="none"/>'
    s += f'<g class="face"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}"/>'
    if dot:
        s += (f'<circle cx="{x + 40}" cy="{y + h / 2}" r="21" fill="{dot}" stroke="none"/>'
              f'<text x="{x + 40}" y="{y + h / 2 + 11}" text-anchor="middle" class="art-key" fill="{INK}" stroke="none">{letter}</text>'
              f'<text x="{x + 74}" y="{y + h / 2 + 8}" class="art-label" fill="{WHITE}" stroke="none">{label}</text>')
    elif label:
        s += f'<text x="{x + w / 2}" y="{y + h / 2 + 45}" text-anchor="middle" class="art-big" fill="{INK}" stroke="none">{label}</text>'
    return s + '</g></g>'


def cursor():
    side = 'M0 0L-16 8L-30 150L-12 162L10 118L34 178L58 188L80 174L52 112L104 108Z'
    face = 'M0 0L-12 162L26 122L52 188L80 174L54 112L104 108Z'
    return (f'<g stroke="{INK}" stroke-width="4" stroke-linejoin="round"><path d="{side}" fill="#8f8f8f"/><path d="{face}" fill="#f4f4f4"/></g>')


def art_console():
    """Answer console in axonometric view, with the cursor pressing the big key."""
    dark = '#2c217e'
    s = [f'<rect width="540" height="540" fill="{LAV}"/>', bands('lav')]
    s.append(f'<g transform="matrix(1 -.24 0 1 0 96)">')
    s.append(f'<path d="M48-90H86V470C86 486 92 494 104 498H92C62 492 48 470 48 440Z" fill="{INK}"/>')
    s.append(f'<rect x="76" y="-120" width="392" height="610" rx="44" fill="{VIOLET}" stroke="{INK}" stroke-width="5"/>')
    for x, y, let, lab, dot in ((132, -84, '?', 'Quiz', WHITE), (326, -84, '!', 'Zata', WHITE), (132, 34, 'A', '1959', EMBER), (326, 34, 'B', '1965', BLUE),
                                (132, 152, 'C', '1969', YELLOW), (326, 152, 'D', '1972', MINT)):
        s.append(pill(x, y, 178 if x < 200 else 172, 100, dark, lab, dot, let))
    s.append(pill(132, 272, 366, 160, '#ffce0a', 'GIOCA!', cls='key'))
    s.append('</g>')
    s.append(f'<g class="sparks" stroke="{WHITE}" stroke-width="5" stroke-linecap="round"><path d="M336 318L318 304M346 300L336 280M368 294V270M390 300L400 280M400 318L420 306M334 340H314"/></g>')
    s.append(f'<g class="cursor" transform="translate(366 330) scale(1.02)">{cursor()}</g>')
    return ''.join(s)


def card_stickers():
    """Pieces for the square cards: phone + window, trophy, dice, paper plane."""
    st = f'stroke="{INK}" stroke-width="2.4" stroke-linejoin="round" stroke-linecap="round"'
    devices = (f'<g {st}><path d="M8 62L96 30C101 28 105 30 107 35L132 88C134 93 132 97 127 99L50 130C45 132 41 130 38 125L6 72C4 68 4 64 8 62Z" transform="translate(2 8)" fill="{INK}"/>'
               f'<path d="M8 62L96 30C101 28 105 30 107 35L132 88C134 93 132 97 127 99L50 130C45 132 41 130 38 125L6 72C4 68 4 64 8 62Z" fill="{LAV}"/>'
               f'<path d="M8 62L96 30C101 28 105 30 107 35L112 45L14 82L6 72C4 68 4 64 8 62Z" fill="{GRAY}"/>'
               f'<path d="M72 66L106 54C111 52 116 54 118 59L138 112C140 117 138 122 133 124L100 137C95 139 90 137 88 132L67 77C65 72 67 68 72 66Z" transform="translate(-4 6)" fill="{INK}"/>'
               f'<path d="M72 66L106 54C111 52 116 54 118 59L138 112C140 117 138 122 133 124L100 137C95 139 90 137 88 132L67 77C65 72 67 68 72 66Z" fill="{MINT}"/>'
               f'<path d="M86 69L99 64" stroke-width="5"/></g>'
               f'<g {st}><path d="M98 14L128 6C134 4 139 7 141 13L147 36C149 42 146 46 140 48L112 56C106 58 101 55 99 49L92 25C90 19 92 16 98 14Z" fill="{BLUE}"/></g>'
               + mark(120, 31, 34, INK, 'rotate(-12) '))
    trophy = (f'<g {st}><path d="M40 34H18C10 34 8 42 10 52C14 70 28 78 46 78M110 34H132C140 34 142 42 140 52C136 70 122 78 104 78" fill="none" stroke-width="10"/>'
              f'<path d="M40 34H18C10 34 8 42 10 52C14 70 28 78 46 78M110 34H132C140 34 142 42 140 52C136 70 122 78 104 78" fill="none" stroke="{YELLOW}" stroke-width="5.500"/>'
              f'<path d="M36 20H114C114 62 108 92 75 98C42 92 36 62 36 20Z" fill="{YELLOW}"/><ellipse cx="75" cy="20" rx="39" ry="9" fill="#fff0a8"/>'
              f'<path d="M66 98H84V114H66Z" fill="{YELLOW}"/><path d="M46 114H104L112 138H38Z" fill="{INK}"/><path d="M50 110H100L106 130H44Z" fill="{VIOLET}"/></g>'
              + mark(75, 58, 38, INK))
    bomb = (f'<g {st}><path d="M98 34C108 18 122 16 130 28" fill="none" stroke-width="5"/><path d="M130 28L136 16M134 32L148 30M126 36L130 48" stroke="{EMBER}" stroke-width="4"/>'
            f'<path d="M82 34L96 26L110 46L96 56Z" fill="{GRAY}"/><circle cx="66" cy="84" r="50" fill="{INK}"/><circle cx="70" cy="80" r="48" fill="{VIOLET}"/>'
            f'<path d="M38 70C42 54 54 46 66 46" fill="none" stroke="{WHITE}" stroke-width="5"/></g>'
            f'<g fill="{WHITE}" stroke="{INK}" stroke-width="2"><circle cx="58" cy="86" r="10"/><circle cx="84" cy="84" r="10"/></g><g fill="{INK}"><circle cx="61" cy="87" r="5"/><circle cx="87" cy="85" r="5"/></g>'
            f'<path d="M58 106C66 100 78 100 86 104" fill="none" stroke="{INK}" stroke-width="3" stroke-linecap="round"/>')
    plane = (f'<g {st}><path d="M8 70L188 8L122 132L88 92Z" fill="{WHITE}"/><path d="M88 92L188 8L72 82Z" fill="{GRAY}"/><path d="M72 82L70 124L92 96L188 8Z" fill="{WHITE}"/>'
             f'<path d="M122 132L188 8L92 96Z" fill="{LAV}"/></g>')
    ballot = (f'<g {st}><path d="M14 46L108 20L136 94L42 124Z" transform="translate(-6 10)" fill="{INK}"/><path d="M14 46L108 20L136 94L42 124Z" fill="{WHITE}"/>'
              f'<path d="M32 58L58 51L66 72L40 80Z" fill="{EMBER}"/><path d="M68 48L100 39L108 60L76 69Z" fill="{BLUE}"/><path d="M44 90L70 82L77 101L51 109Z" fill="{YELLOW}"/><path d="M80 79L112 69L119 88L87 98Z" fill="{MINT}"/></g>')
    return {'devices': (150, 150, devices), 'trophy': (150, 150, trophy), 'bomb': (150, 150, bomb), 'plane': (196, 140, plane), 'ballot': (150, 150, ballot)}


def still(body):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 540 540">{body}</svg>\n'


SPRITE = {
    'mark': (100, 100, mark(50, 47, 100)),
    'coin-mint': (140, 140, coin(MINT, stars=True)),
    'coin-yellow': (140, 140, coin(YELLOW, stars=True)),
    'smile': (140, 140, coin(YELLOW, face='smile') + eyes()),
    'seal': (150, 140, seal()),
    'rocket': (150, 190, rocket()),
    'deck': (150, 140, deck()),
    'console': (540, 540, art_console()),
    'arrow': (12, 12, '<path d="M2 10L9.500 2.500M3.500 2H10V8.500" fill="none" stroke="currentColor" stroke-width="1.900"/>'),
    **card_stickers(),
}

STILLS = {
    'art-coins': art_coins(),
    'bg-lav': f'<rect width="540" height="540" fill="{LAV}"/>' + bands('lav'),
    'bg-mint': f'<rect width="540" height="540" fill="{MINT}"/>' + bands('mint'),
    'bg-blue': f'<rect width="540" height="540" fill="{BLUE}"/>' + bands('blue'),
    'bg-yellow': f'<rect width="540" height="540" fill="{YELLOW}"/>' + bands('yellow'),
}


def tidy(s):
    return re.sub(r'(\.\d*?[1-9])0+(?=[^\d])', r'\1', s)


if __name__ == '__main__':
    for name, body in STILLS.items():
        with open(f'site/img/{name}.svg', 'w', encoding='utf-8', newline='\n') as f:
            f.write(tidy(still(body)))
    for page in ('index.html', '404.html'):
        with open(page, encoding='utf-8') as f:
            html = f.read()
        used = set(re.findall(r'<use href="#([\w-]+)"', re.sub(r'<!-- art:start -->.*<!-- art:end -->', '', html, flags=re.S)))
        unknown = used - set(SPRITE)
        if unknown:
            raise SystemExit(f'{page}: no drawing called {sorted(unknown)}')
        symbols = '\n'.join(f'    <symbol id="{n}" viewBox="0 0 {w} {h}" overflow="visible">{tidy(b)}</symbol>' for n, (w, h, b) in SPRITE.items() if n in used)
        block = f'<!-- art:start -->\n  <svg class="sprite" aria-hidden="true" focusable="false">\n{symbols}\n  </svg>\n  <!-- art:end -->'
        html, found = re.subn(r'<!-- art:start -->.*<!-- art:end -->', lambda _: block, html, flags=re.S)
        if not found:
            raise SystemExit(f'{page}: art:start / art:end comments not found')
        with open(page, 'w', encoding='utf-8', newline='\n') as f:
            f.write(html)
        print(page, len(used), 'drawings')
