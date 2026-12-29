"""Draw the README banners of the smaller projects, in the same harbour as the lighthouse.

    .venv/bin/python tower/banners.py path/to/fonts path/to/projects [name ...]

Writes projects/<name>/banner.svg for every project below whose folder exists.
See build.py for the fonts it needs.
"""
from pathlib import Path
from random import Random
import re
import sys

from build import (CORAL, CORALD, CREAM, CSS, DEFS, GOLD, GOLDD, INK, SHADE, TEAL, WOOD, WOODD, WOODL,
                   boat, circ, cloud, crest, g, gull, line, p, rect, rocks, settle, t, wave, width)

W, H, SEA = 1200, 320, 238
WINE, VIOLET, SKY = '#8a2846', '#4f3cc0', '#8fd0da'


def save(path, body, alt, css, sea=SEA):
    style = ''.join(CSS[c] for c in dict.fromkeys(css)) + '@media(prefers-reduced-motion:reduce){*{animation:none!important}}'
    defs = DEFS['sky'].format(sea=sea, end=H) + DEFS['sea'].format(sea=sea, end=H + 40)
    body, letters = settle(body)
    path.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img"><title>{alt}</title>'
                    f'<style>{style}</style><defs>{defs}{letters}<clipPath id="card"><rect width="{W}" height="{H}" rx="20"/></clipPath></defs>'
                    f'<g clip-path="url(#card)">{body}</g></svg>\n', encoding='utf-8')
    return path.stat().st_size


def scene(name, seed, picture, sea=SEA, birds=((620, 86, 1), (662, 118, .75), (1140, 74, .85))):
    """White card on the left with the name, sky on the right, one sea under both."""
    rnd, o = Random(seed), rect(0, 0, W, H, '#fff') + rect(560, 0, W, sea + 8, 'url(#sky)')
    y = -14
    while y < sea + 20:
        o += circ(562 + rnd.uniform(-12, 10), y, rnd.uniform(26, 46), '#fff')
        y += rnd.uniform(30, 46)
    o += circ(1080, 84, 50, '#ffd873') + cloud(1118, 132, .95, '#fff', 'drift') + cloud(742, 78, .7, '#fff', 'drift')
    o += ''.join(gull(x, y, s, 'fly') for x, y, s in birds)
    o += p(wave(560 if sea < SEA else -10, W + 40, sea, 5, 30) + f'V{H + 4}H{530 if sea < SEA else -40}z', 'url(#sea)')
    if sea < SEA:  # deep water on the right only, so the name keeps its white page
        y = sea - 6
        while y < H + 30:
            o += circ(548 + rnd.uniform(-10, 8), y, rnd.uniform(28, 42), '#fff')
            y += rnd.uniform(26, 38)
    words = name.split()
    size = min([104] + [104 * 480 / width(w, 104, 'k') for w in words])
    top = (H if sea < SEA else SEA) / 2 + size * .36 - (len(words) - 1) * size * .46
    o += ''.join(t(42, top + i * size * .92, w, size, 'k') for i, w in enumerate(words))
    o += picture
    if sea < SEA:
        return o
    o += g(line(wave(-10, W + 80, SEA + 20, 4, 30), '#fff', 3, 'opacity=".75"'), 0, 0, 'swell')
    return o + crest(120, SEA + 48, o=.4) + crest(420, SEA + 60, o=.35) + crest(1090, SEA + 56, o=.4)


def crate(x, y, s, fill, side='#0002'):
    """A crate whose bottom edge is centred on (x, y)."""
    a = s / 2
    return (rect(x - a, y - s, s, s, fill, 3) + line(f'M{x - a + 4} {y - s + 4}L{x + a - 4} {y - 4}M{x + a - 4} {y - s + 4}L{x - a + 4} {y - 4}', side, 4)
            + rect(x - a + 2, y - s + 2, s - 4, s - 4, 'none', 2, f'stroke="{side}" stroke-width="4"'))


def small_boat(length, hull, mast=True, sail='#fff'):
    a = length / 2
    o = (line('M0-8V-52', WOODD, 4) + p('M4-52L30-14H4z', sail) + p('M-4-46V-14H-24z', sail, 'opacity=".75"')) if mast else ''
    return o + p(f'M{-a}-12H{a}Q{a - 6} 10 {a - 22} 10H{-a + 16}Q{-a + 4} 8 {-a}-12z', hull)


def trace_lens():
    """A convoy; the lens has found the slow boat."""
    o = ''
    for x, n in ((648, 62), (1052, 74), (1140, 58)):
        o += g(small_boat(n, TEAL), x, SEA + 6, 'bob')
    lens = '<clipPath id="lens"><circle cx="848" cy="176" r="106"/></clipPath>'
    big = rect(730, 60, 240, 240, '#dff1f2') + p(wave(720, 980, 222, 6, 34) + 'V310H700z', '#4fa9a4')
    big += g(boat('cargo').replace(CORALD, GOLDD).replace(f'fill="{INK}"', f'fill="{GOLDD}"', 0), 846, 226, 'bob', 1.02)
    o += line('M930 250L1000 306', WOODD, 26) + line('M930 250L1000 306', WOOD, 18)
    o += f'<defs>{lens}</defs><g clip-path="url(#lens)">{big}</g>'
    o += circ(848, 176, 106, 'none', f'stroke="{GOLDD}" stroke-width="16"') + circ(848, 176, 106, 'none', f'stroke="{GOLD}" stroke-width="9"')
    return o + line('M786 116A84 84 0 0 1 822 96', '#fff', 7, 'opacity=".9"'), ('bob',)


def blind_pair():
    """Two boats that differ only in the letter on the sail."""
    o = ''
    for x, c in ((742, 'A'), (988, 'B')):
        b = line('M0-14V-190', WOODD, 7) + p('M7-186C74-150 92-84 92-34H7z', '#fff') + p('M-7-170C-42-124-58-76-58-34H-7z', '#f4dfe5')
        b += t(38, -66, c, 62, 'k', WINE, 'm')
        b += p('M-92-22H104Q96 24 58 24H-52Q-84 22-92-22z', WINE)
        # A cloth hides the name on the hull.
        b += p('M-44-14H52l-5 21q-8 7-16 0t-16 0t-16 0t-16 0t-16 0z', CREAM) + line('M-44-14H52', SHADE, 5)
        o += g(b, x, SEA + 2, 'bob')
    return o + g(circ(0, -14, 17, GOLD) + rect(-17, -20, 34, 9, '#fff') + line('M0-31V-46', INK, 4) + circ(0, -48, 5, CORAL), 1140, SEA + 8, 'bob'), ('bob',)


def save_diff():
    """The same barge before and after: one crate gone, two new."""
    def barge(x, crates, flag):
        b = ''.join(crate(cx, -14, 50, fill) if fill else rect(cx - 25, -64, 50, 50, 'none', 4, f'stroke="{INK}" stroke-width="3.5" stroke-dasharray="8 7" opacity=".55"') for cx, fill in crates)
        b += p('M-122-16H122L108 22H-104z', INK) + p('M-116 0H116L108 22H-104z', VIOLET)
        b += line('M112-16V-112', WOODD, 6) + p('M112-112h56l-12 19l12 19h-56z', '#fff') + t(133, -82, flag, 34, 'k', VIOLET, 'm')
        return g(b, x, SEA + 2, 'bob')
    o = barge(734, ((-82, '#4fa9a4'), (-26, '#b9a8f3'), (30, None)), '1')
    o += line('M916 150h44m-13-13l13 13l-13 13', INK, 6)
    return o + barge(1010, ((-82, '#4fa9a4'), (-26, None), (30, GOLD), (84, CORAL)), '2'), ('bob',)


def playcheck():
    """A dock crane holds the package while it is checked."""
    o = rect(690, SEA - 34, 540, 26, WOODL, 3) + rect(690, SEA - 14, 540, 12, WOODD) + ''.join(rect(x, SEA - 10, 18, 70, WOODD) for x in (722, 852, 982, 1112))
    o += line('M760 204V52M812 204V52', INK, 9) + line('M760 200L812 150L760 100L812 56', INK, 5) + line('M716 52H1010', INK, 11) + line('M786 52L786 26L950 52M786 26L720 52', INK, 4)
    o += rect(748, 56, 76, 40, CORAL, 5) + rect(790, 64, 26, 22, '#dff1f2', 3)
    o += line('M958 56V104', INK, 4) + line('M958 102L920 122M958 102L996 122', INK, 4)
    o += g(rect(-52, 0, 104, 82, GOLD, 6) + rect(-52, 0, 104, 14, GOLDD, 6) + rect(-10, 14, 20, 68, '#fff6dc') + ''.join(rect(-10 if k % 2 else 0, 18 + k * 8, 10, 4, INK) for k in range(4)) + t(0, 74, 'ZIP', 26, 'k', INK, 'm'), 958, 120)
    board = rect(-46, -118, 92, 118, WOODD, 7) + rect(-38, -106, 76, 98, '#fff', 3) + rect(-18, -124, 36, 16, INK, 5)
    board += ''.join(line(f'M-26 {y}l6 6l10-12', c, 5) + line(f'M2 {y}h26', '#bccfcb', 6) for y, c in ((-84, TEAL), (-60, TEAL)))
    board += line('M-26-40l13 13m0-13l-13 13', CORAL, 5) + line('M2-33h26', '#bccfcb', 6)
    return o + g(board, 1112, SEA - 34), ()


def shipped(kind, x=880, s=1.62, css=('bob', 'ghost')):
    return g(boat(kind), x, SEA + 4, 'bob', s), css


def speed():
    pic, css = shipped('speed', 912, 1.9)
    return pic.replace('stroke="#fff" stroke-width="2"', f'stroke="{INK}" stroke-width="2" opacity=".6"'), css


def puzzle():
    o = ''.join(circ(x, SEA + 34, 17, 'none', f'stroke="{GOLD}" stroke-width="5"') + p(f'M{x} {SEA + 25}l9 9l-9 9l-9-9z', GOLD) for x in (656, 716))
    pic, css = shipped('tug', 930, 1.62)
    return o + pic, css


def shelf():
    pic, css = shipped('cargo', 884, 1.6)
    return pic, css


def knowledge():
    """A tree on an open book. Each crown is a topic, sized by its number of notes."""
    o = rocks(880, SEA + 12, .8)
    o += p(f'M700 {SEA - 4}Q790 {SEA - 40} 880 {SEA - 8}Q970 {SEA - 40} 1060 {SEA - 4}V{SEA + 12}Q970 {SEA - 22} 880 {SEA + 12}Q790 {SEA - 22} 700 {SEA + 12}z', CORAL)
    o += p(f'M712 {SEA - 12}Q794 {SEA - 44} 880 {SEA - 12}Q966 {SEA - 44} 1048 {SEA - 12}V{SEA - 2}Q966 {SEA - 32} 880 {SEA}Q794 {SEA - 32} 712 {SEA - 2}z', '#fff')
    o += line(f'M880 {SEA - 14}C878 178 884 150 880 118M880 172C850 156 812 150 790 128M880 160C912 146 950 142 972 116M880 136C862 110 846 92 838 70M880 130C900 104 912 88 926 62', WOODD, 15)
    o += line(f'M880 {SEA - 14}C878 178 884 150 880 118M880 172C850 156 812 150 790 128M880 160C912 146 950 142 972 116M880 136C862 110 846 92 838 70M880 130C900 104 912 88 926 62', WOOD, 8)
    for n, x, y, c in ((38, 984, 104, '#e88a87'), (22, 930, 52, '#a985c9'), (13, 842, 50, CORAL), (12, 776, 118, '#4f9fb0'), (8, 876, 100, '#7dbf8e'), (7, 812, 88, GOLD)):
        r = 11.5 * n ** .5
        o += circ(x, y, r, c) + ''.join(line(f'M{x + dx * r:.0f} {y + dy * r:.0f}q6-9 13-2', '#fff', 3, 'opacity=".6"') for dx, dy in ((-.45, -.1), (.1, .35), (.05, -.45)))
    return o, ()


def code_lab():
    """Twenty-three boats at their berths, one per project."""
    rnd, o, k = Random(5), '', 0
    hulls = (TEAL, CORAL, GOLD, '#4f9fb0', INK, WINE, VIOLET)
    for row, (n, y, s) in enumerate(((7, 186, .9), (8, 240, 1.02), (8, 302, 1.14))):
        o += rect(612, y - 15, 640, 7, WOODL) + rect(612, y - 8, 640, 5, WOODD)
        for i in range(n):
            x = 622 + (i + .5) * 560 / n
            o += g(small_boat(58, hulls[k % 7], sail=('#fff', '#fff3cf', '#e3f3f2')[rnd.randrange(3)]), x, y, 'bob', s)
            k += 1
    assert k == 23
    return o, ('bob',)


PROJECTS = {
    'trace-lens': ('Trace Lens', trace_lens),
    'blind-pair': ('Blind Pair', blind_pair),
    'save-diff': ('Save Diff', save_diff),
    'playcheck': ('Playcheck', playcheck),
    'rollback-lab': ('Rollback Lab', speed),
    'puzzle-foundry': ('Puzzle Foundry', puzzle),
    'shelf-pilot': ('Shelf Pilot', shelf),
    'akuya-knowledge': ('Knowledge', knowledge),
    'akuya-code-lab': ('Code Lab', code_lab),
}

if __name__ == '__main__':
    root, only = Path(sys.argv[2]), sys.argv[3:]
    for i, (key, (name, draw)) in enumerate(PROJECTS.items()):
        if (only and key not in only) or not (root / key).is_dir():
            continue
        (art, css), sea = draw(), 150 if key == 'akuya-code-lab' else SEA
        size = save(root / key / 'banner.svg', scene(name, 30 + i, art, sea), name, (*css, 'drift', 'fly', 'swell'), sea)
        print(f'{key:18}{size / 1024:6.1f} KB')
