"""Draw the lighthouse on github.com/SteinsGatee.

Every picture in this folder comes from this file. To change a sentence or add a
project, edit WORDS or FLEET, then run:

    python3 -m venv .venv && .venv/bin/pip install uharfbuzz
    .venv/bin/python tower/build.py path/to/fonts

The fonts folder needs two open-licensed (OFL) variable fonts from Google Fonts,
saved as NotoSansSC.ttf and Archivo.ttf. Letters are written as outlines, so the
page looks the same on every computer.

The planner blocks, the note and the draft shown in the rooms are real output of
SteinsGatee/agent-learning/daymark-local for the sample sentence.
"""
from pathlib import Path
from random import Random
import math
import re
import sys

import uharfbuzz as hb

HERE = Path(__file__).resolve().parent
FONTS = Path(sys.argv[1] if len(sys.argv) > 1 else HERE / 'fonts')

INK, MUTE, TEAL = '#10343a', '#4a6669', '#17655f'
CORAL, CORALD, GOLD, GOLDD = '#dd5c3e', '#b4422a', '#ffc64f', '#d9962a'
CREAM, SHADE = '#fff8ea', '#eadfca'
WOOD, WOODD, WOODL = '#bd7a47', '#8b5230', '#d79a63'

# ---------------------------------------------------------------- words

WORDS = {
    'hero': dict(
        zh=['排日程、查笔记、写消息，都在我自己的电脑上完成。'],
        en=['It plans my day, searches my notes and drafts my messages, all on my own computer.']),
    'listen': dict(
        title=('听懂一句话', 'Reads one sentence'),
        zh=['从一句中文里读出任务、时长、截止时间和先后顺序。结果先给我核对，每一项都能改。'],
        en=['It pulls the tasks, durations, deadline and order out of one Chinese sentence. I check the result and can edit every field.'],
        note=['图中是这句话的真实解析结果。', 'The sample reads: “By 17:00 Friday, check returns for 45 minutes, then spend 30 on the weekly report.”'],
        link='assistant_engine.py'),
    'plan': dict(
        title=('把事情排进空档', 'Fits work into free time'),
        zh=['会议和午休不动，前后留出缓冲。任务按截止时间和先后顺序排进空档，排不下会说明原因。'],
        en=['Meetings and lunch stay put, with a buffer around them. Tasks fill the gaps by deadline and order. If one won’t fit, it says why.'],
        note=['图中是真实排程结果，两场会议为示例。', 'Real planner output for that sentence, around two sample meetings.'],
        link='agenda.py'),
    'notes': dict(
        title=('先找原文，再动笔', 'Finds the source, then writes'),
        zh=['在 100 篇笔记里按段检索，结果带出处。草稿会核对时间、数字和否定词，由我自己复制发出。'],
        en=['It searches 100 notes by paragraph and cites the passage. Drafts are checked for times, numbers and negations. I copy and send them myself.'],
        note=['100 本书对应 100 篇笔记，颜色按主题分。', '100 books, one per note, coloured by topic. The open one says rework breaks even at 12.5%.'],
        link='knowledge.py'),
    'engine': dict(
        title=('一个小模型，三套 LoRA', 'One small model, three adapters'),
        zh=['底座是 Qwen3 0.6B。我在自己的 Mac 上训练了三套 LoRA，分别负责判断意图、理清先后和写正文。'],
        en=['The base is Qwen3 0.6B. I trained three LoRA adapters on my own Mac for intent, task order and writing.'],
        note=['分数取自首轮独立合成测试，含模型和规则。', 'Scores: first run on held-out synthetic tests, model and rules together.'],
        link='exam.py'),
    'door': dict(
        title=('门只开在本机', 'The door opens only on this Mac'),
        facts=[('只读取日历的忙闲时段', 'Reads only busy times from the calendar'),
               ('先预览，我确认后才保存', 'Previews first, saves after I confirm'),
               ('没有发送、付款或删日程的功能', 'Cannot send, pay or delete events')],
        link='README.md'),
}

FLEET = [
    dict(key='shelf-pilot', name='Shelf Pilot', boat='cargo',
         zh='电商经营 Agent。从 53.6 万条真实历史明细里查销售、冲销和搭配，生成简报和待办。',
         en='A retail agent. Queries 536k real order lines for sales, reversals and baskets, then writes a brief and to-dos.'),
    dict(key='crew-lab', name='Crew Lab', boat='crew',
         zh='几个 Agent 并行审校同一份周报。数字对不上时，逐条查证、退回、重跑。',
         en='Several agents review one report in parallel. When numbers disagree, trace them, send back and rerun.'),
    dict(key='agent-dojo', name='Agent Dojo', boat='dojo',
         zh='六个动手实验。先让 Agent 答错库存，再修好它的工具调用。',
         en='Six hands-on labs. Watch an agent get the stock count wrong, then fix its tool call.'),
    dict(key='rollback-lab', name='Rollback Lab', boat='speed',
         zh='可玩的机甲对战。加上延迟和丢包，逐帧看预测怎样被纠正。',
         en='A playable mech duel. Add lag and packet loss, then watch each wrong guess get corrected.'),
    dict(key='puzzle-foundry', name='Puzzle Foundry', boat='tug',
         zh='生成有解的推箱子关卡，用 A* 验证最少推动次数。',
         en='Generates solvable Sokoban levels and verifies the fewest pushes with A*.'),
    dict(key='crab', name='Crab', boat='crab',
         zh='把一项任务分给几个 Agent 并行做，结果集中验收或退回。',
         en='Splits one task across several agents, then lets me accept or return the results in one place.'),
]

# Notes per topic in akuya-knowledge/notes.json, 100 in total.
BOOKS = [(38, CORAL), (22, TEAL), (13, GOLD), (12, '#4f9fb0'), (8, '#f0a07c'), (7, INK)]

# ---------------------------------------------------------------- lettering

_face = {}
for _n in ('NotoSansSC', 'Archivo'):
    _face[_n] = hb.Face(hb.Blob.from_file_path(str(FONTS / f'{_n}.ttf')))
_WEIGHT = {'m': (480, 480, 100), 'b': (700, 680, 104), 'k': (900, 820, 112)}
_fonts = {}
_CJK = re.compile(r'[\u2e80-\u9fff\u3000-\u303f\uff00-\uffef]')


def _font(cjk, w):
    if (cjk, w) not in _fonts:
        f = hb.Font(_face['NotoSansSC' if cjk else 'Archivo'])
        zh, la, wd = _WEIGHT[w]
        f.set_variations({'wght': zh} if cjk else {'wght': la, 'wdth': wd})
        _fonts[cjk, w] = f
    return _fonts[cjk, w]


def _runs(s):
    out = []
    for ch in s:
        cjk = bool(_CJK.match(ch))
        if ch == ' ' and out:
            cjk = out[-1][0]
        if out and out[-1][0] == cjk:
            out[-1][1] += ch
        else:
            out.append([cjk, ch])
    return out


def _shape(s, size, w):
    """Yield (font, glyph id, x, scale) and finally the width."""
    x, res = 0.0, []
    for cjk, part in _runs(s):
        f = _font(cjk, w)
        buf = hb.Buffer()
        buf.add_str(part)
        buf.guess_segment_properties()
        hb.shape(f, buf, {'kern': True, 'liga': False})
        k = size / f.face.upem
        for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
            if info.codepoint == 0:
                raise SystemExit(f'No glyph for something in: {s!r}')
            res.append((f, info.codepoint, x + pos.x_offset * k, k))
            x += pos.x_advance * k
    return res, x


def width(s, size, w='m'):
    return _shape(s, size, w)[1]


class _Pen:
    """Collect an outline as short relative SVG commands."""
    def __init__(self):
        self.d, self.at, self.start = [], (0, 0), (0, 0)

    def place(self, x, y, k):
        self.o = (x, y, k)

    def _p(self, pts):
        ox, oy, k = self.o
        out, base = [], self.at
        for px, py in pts:
            q = (round((ox + px * k) * 10), round((oy - py * k) * 10))
            out += [q[0] - base[0], q[1] - base[1]]
        self.at = q
        s = ''
        for v in out:
            a = f'{v / 10:g}'.replace('0.', '.', 1) if abs(v) < 10 else f'{v / 10:g}'
            s += a if (a[0] == '-' or not s) else ' ' + a
        return s

    def moveTo(self, p):
        self.d.append('m' + self._p([p]))
        self.start = self.at

    def lineTo(self, p):
        self.d.append('l' + self._p([p]))

    def qCurveTo(self, *pts):
        pts = list(pts)
        while len(pts) > 2:
            c, n = pts[0], pts[1]
            mid = ((c[0] + n[0]) / 2, (c[1] + n[1]) / 2)
            self.d.append('q' + self._p([c, mid]))
            pts.pop(0)
        self.d.append('q' + self._p(pts))

    def curveTo(self, *pts):
        self.d.append('c' + self._p(pts))

    def closePath(self):
        self.d.append('z')
        self.at = self.start

    endPath = closePath


_ids, _outline = {}, {}


def t(x, y, s, size, w='m', fill=INK, anchor='s'):
    glyphs, total = _shape(s, size, w)
    x -= {'s': 0, 'm': total / 2, 'e': total}[anchor]
    out = []
    for f, gid, gx, k in glyphs:
        key = (id(f), gid, size)
        if key not in _ids:
            pen = _Pen()
            pen.place(0, 0, k)
            f.draw_glyph_with_pen(gid, pen)
            _ids[key] = f'g{len(_ids)}'
            _outline[_ids[key]] = ''.join(pen.d)
        if _outline[_ids[key]]:
            out.append(f'<use href="#{_ids[key]}" x="{x + gx:.1f}"/>')
    return f'<g fill="{fill}" transform="translate(0 {y:.1f})">{"".join(out)}</g>'


def settle(body):
    """Inline letters used once, define the repeated ones, and number them per picture."""
    count = {}
    for name in re.findall(r'<use href="#(g\d+)"', body):
        count[name] = count.get(name, 0) + 1
    short, defs = {}, []
    for name, n in count.items():
        if n > 1:
            short[name] = f'l{len(short)}'
            defs.append(f'<path id="{short[name]}" d="{_outline[name]}"/>')

    def swap(m):
        name, x = m[1], m[2].removesuffix('.0')
        if name in short:
            return f'<use href="#{short[name]}" x="{x}"/>'
        return f'<path d="M{x} 0{_outline[name]}"/>'
    return re.sub(r'<use href="#(g\d+)" x="([-\d.]+)"/>', swap, body), ''.join(defs)


_NOSTART = '，。、；：？！）》」”’%,.;:?!)'


def wrap(s, limit, size, w='m'):
    tokens = re.findall(r'[\u2e80-\u9fff\u3000-\u303f\uff00-\uffef]|[^\s\u2e80-\u9fff\u3000-\u303f\uff00-\uffef]+|\s+', s)
    units = []
    for tok in tokens:
        if units and tok[0] in _NOSTART:
            units[-1] += tok
        else:
            units.append(tok)
    lines, cur = [], ''
    for u in units:
        # A trailing full-width mark may hang a little past the edge.
        probe = (cur + u).rstrip()
        slack = size * .5 if probe and probe[-1] in '，。、' else 0
        if cur and width(probe, size, w) > limit + slack:
            lines.append(cur.strip())
            cur = u.lstrip()
        else:
            cur += u
    if cur.strip():
        lines.append(cur.strip())
    return lines


class Column:
    """Stack paragraphs downwards and remember where they end."""
    def __init__(self, x, y, limit):
        self.x, self.y, self.limit, self.out = x, y, limit, []

    def add(self, s, size, w='m', fill=INK, lead=1.5, gap=0):
        self.y += gap
        for line in wrap(s, self.limit, size, w):
            self.y += size * lead
            self.out.append(t(self.x, self.y - size * (lead - 1) * .5 - size * .12, line, size, w, fill))
        return self

    def link(self, label, gap=14, size=14):
        self.y += gap
        w = width(label, size, 'b')
        self.y += size * 1.4
        b = self.y - size * .32
        self.out.append(t(self.x, b, label, size, 'b', TEAL))
        ax = self.x + w + 8
        self.out.append(f'<path d="M{ax:.1f} {b - 1:.1f}l8-8m-7 0h7v7" fill="none" stroke="{TEAL}" stroke-width="2"/>'
                        f'<path d="M{self.x} {b + 5:.1f}h{w:.1f}" stroke="{TEAL}" stroke-width="1.2" opacity=".45"/>')
        return self

    def svg(self):
        return ''.join(self.out)

# ---------------------------------------------------------------- shapes


def rect(x, y, w, h, fill, r=0, extra=''):
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" fill="{fill}"' + (f' rx="{r:g}"' if r else '') + f' {extra}/>'


def circ(x, y, r, fill, extra=''):
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{fill}" {extra}/>'


def p(d, fill='none', extra=''):
    return f'<path d="{d}" fill="{fill}" {extra}/>'


def line(d, color=INK, w=2, extra=''):
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{w:g}" stroke-linecap="round" stroke-linejoin="round" {extra}/>'


def g(inner, x=0, y=0, cls='', s=1, extra=''):
    tr = f' transform="translate({x:g} {y:g}){f" scale({s:g})" if s != 1 else ""}"' if (x or y or s != 1) else ''
    if cls:
        return f'<g{tr} {extra}><g class="{cls}">{inner}</g></g>'
    return f'<g{tr} {extra}>{inner}</g>'


def cloud(x, y, s=1, fill='#fff', cls=''):
    return g(p('M-62 0a18 18 0 0 1 6-35a27 27 0 0 1 47-14a34 34 0 0 1 56 15a17 17 0 0 1 15 34z', fill), x, y, cls, s)


def gull(x, y, s=1, cls=''):
    return g(line('M-13-4q8-6 13 4q6-10 14-5', INK, 2.4), x, y, cls, s)


CSS = {
    'beam': '.beam{animation:beam 11s cubic-bezier(.45,0,.55,1) infinite alternate}@keyframes beam{0%,12%{transform:scaleX(1)}88%,to{transform:scaleX(-1)}}',
    'glow': '.glow{animation:glow 5.5s ease-in-out infinite}@keyframes glow{50%{opacity:.55}}',
    'drift': '.drift{animation:drift 26s ease-in-out infinite alternate}@keyframes drift{to{transform:translateX(26px)}}',
    'fly': '.fly{animation:fly 9s ease-in-out infinite alternate}@keyframes fly{to{transform:translate(-26px,-12px)}}',
    'tail': '.tail{animation:tail 3.4s ease-in-out infinite alternate}@keyframes tail{to{transform:rotate(-16deg)}}',
    'spin': '.spin{animation:spin 14s linear infinite}@keyframes spin{to{transform:rotate(360deg)}}',
    'back': '.back{animation:back 14s linear infinite}@keyframes back{to{transform:rotate(-360deg)}}',
    'slot': '.slot,.slot2,.ok{animation:slot 11s cubic-bezier(.3,.7,.2,1) infinite}.slot2{animation-name:slot2}.ok{animation-name:ok}'
            '@keyframes slot{0%,66%{transform:none}72%,76%{transform:translateX(250px)}84%,to{transform:none}}'
            '@keyframes slot2{0%,68%{transform:none}74%,82%{transform:translateX(250px)}90%,to{transform:none}}'
            '@keyframes ok{0%,66%{opacity:1}67%,92%{opacity:0}95%,to{opacity:1}}',
    'mark': '.mark{animation:mark 9s ease-in-out infinite}@keyframes mark{0%,74%{transform:none}75%{transform:scaleX(0)}90%,to{transform:none}}',
    'pull': '.pull{animation:pull 9s ease-in-out infinite}@keyframes pull{0%,70%{transform:none}78%{transform:translateY(12px)}88%,to{transform:none}}',
    'need': '.need{animation:need 3.1s ease-in-out infinite alternate}@keyframes need{to{transform:rotate(-3deg)}}',
    'bob': '.bob{animation:bob 5s ease-in-out infinite alternate}@keyframes bob{0%{transform:translateY(2px) rotate(-1.4deg)}to{transform:translateY(-3px) rotate(1.4deg)}}',
    'swell': '.swell{animation:swell 7s ease-in-out infinite alternate}@keyframes swell{to{transform:translateX(-24px)}}',
    'claw': '.claw{animation:claw 1.8s ease-in-out infinite alternate}@keyframes claw{to{transform:rotate(-14deg)}}',
    'ghost': '.ghost{animation:ghost 3.6s ease-in-out infinite}@keyframes ghost{0%,to{transform:none}50%{transform:translateX(16px)}}',
}

DEFS = {
    'sky': '<linearGradient id="sky" gradientUnits="userSpaceOnUse" x1="0" x2="0" y1="0" y2="{sea}"><stop stop-color="#a9d8e4"/><stop offset=".55" stop-color="#d3ecec"/><stop offset=".86" stop-color="#fdf0d2"/><stop offset="1" stop-color="#ffd9a6"/></linearGradient>',
    'sea': '<linearGradient id="sea" gradientUnits="userSpaceOnUse" x1="0" x2="0" y1="{sea}" y2="{end}"><stop stop-color="#7cc7c0"/><stop offset=".4" stop-color="#3f9c98"/><stop offset="1" stop-color="#135a5c"/></linearGradient>',
    'ray': '<linearGradient id="ray" gradientUnits="userSpaceOnUse" x1="0" x2="-640" y1="0" y2="0"><stop stop-color="#ffd76a" stop-opacity=".85"/><stop offset=".45" stop-color="#ffe6a0" stop-opacity=".6"/><stop offset="1" stop-color="#fff3cf" stop-opacity="0"/></linearGradient>',
    'hatch': '<pattern id="hatch" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><path d="M0 0v7" stroke="#8fb0ae" stroke-width="3"/></pattern>',
}


def clip_id(name, d):
    return f'<clipPath id="{name}"><path d="{d}"/></clipPath>'

# ---------------------------------------------------------------- rooms
# Each room is drawn around x = 0 with its ceiling at y = 0.


def lamp(x, drop, color=TEAL):
    return (line(f'M{x} 0V{drop}', INK, 2) + p(f'M{x - 23} {drop + 17}q3-20 23-20t23 20z', color)
            + p(f'M{x - 9} {drop + 17}a9 7 0 0 0 18 0z', '#fff0b8'))


def room_listen(w, h):
    a = w / 2
    o = rect(-a - 30, 0, w + 60, h, '#ffe9b8')
    o += p(f'M-{a + 30} {h - 92}h{w + 60}v92h-{w + 60}z', '#f8d68c')
    o += ''.join(line(f'M{x} {h - 92}V{h}', '#edc472', 2) for x in range(-200, 201, 28))
    o += line(f'M-{a + 30} {h - 92}h{w + 60}', '#dcae58', 3)
    # The sentence, on telegraph paper.
    top = 22
    o += p(f'M-130 {top + 4}q8-8 16-4h236q10 0 10 9v54q0 9-10 9h-238q-14 0-14-12z', '#dcb468', 'opacity=".55" transform="translate(4 5)"')
    o += p(f'M-130 {top + 4}q8-8 16-4h236q10 0 10 9v54q0 9-10 9h-238q-14 0-14-12z', '#fff')
    l1, l2 = '周五 17 点前先核对退货明细', '45 分钟，再整理周报 30 分钟'
    fs = 16
    x1, x2 = -width(l1, fs, 'b') / 2, -width(l2, fs, 'b') / 2

    def under(line_s, x0, part, y, color):
        i = line_s.index(part)
        s = x0 + width(line_s[:i], fs, 'b')
        return g(rect(0, 0, width(part, fs, 'b'), 7, color), s, y, 'mark')
    o += under(l1, x1, '周五 17 点前', top + 27, '#f7b8a4') + under(l1, x1, '核对退货明细', top + 27, '#a9d9d2')
    o += under(l2, x2, '45 分钟', top + 54, '#ffdc83') + under(l2, x2, '整理周报', top + 54, '#a9d9d2') + under(l2, x2, '30 分钟', top + 54, '#ffdc83')
    o += t(x1, top + 31, l1, fs, 'b') + t(x2, top + 58, l2, fs, 'b')
    # Two task cards tied together in order.
    cy = 112
    for x, tilt, zh, en, dur, col in ((-68, -1.6, '核对退货明细', 'Check returns', '45 min', TEAL), (70, 1.4, '整理周报', 'Weekly report', '30 min', TEAL)):
        card = rect(-59, 5, 122, 78, '#d9ab55', 5, 'opacity=".5"') + rect(-61, 0, 122, 78, '#fff', 5)
        card += t(0, 27, zh, 16, 'b', INK, 'm') + t(0, 46, en, 13, 'm', MUTE, 'm')
        card += rect(-31, 53, 62, 18, '#ffe7a8', 9) + t(0, 66.5, dur, 13, 'b', INK, 'm')
        o += g(card, x, cy, extra='') .replace('<g transform="', f'<g transform="rotate({tilt} {x} {cy}) ', 1)
    o += line(f'M-68 {cy + 1}C-40 {cy - 17} 42 {cy - 17} 68 {cy}', CORAL, 2.4)
    o += line(f'M60 {cy - 9}l9 9l-12 2', CORAL, 2.4)
    o += circ(-68, cy + 1, 5, CORAL) + circ(70, cy + 1, 5, CORAL)
    tag = '周五 17:00 前 · due Fri 17:00'
    tw = width(tag, 13.5, 'b') + 24
    o += rect(-tw / 2, cy + 88, tw, 25, CORALD, 12.5) + t(0, cy + 105, tag, 13.5, 'b', '#fff', 'm')
    # Desk, telegraph, tape reel, cup.
    d = h - 46
    o += rect(-a - 20, d, w + 40, 11, WOODL) + rect(-a - 20, d + 11, w + 40, 50, WOOD) + rect(-a - 20, d + 11, w + 40, 7, WOODD)
    o += rect(-18, d + 25, 36, 11, WOODD, 3) + circ(0, d + 30, 3, GOLD)
    reel = circ(0, 0, 27, '#fff') + circ(0, 0, 27, 'none', f'stroke="{SHADE}" stroke-width="3"') + circ(0, 0, 18, 'none', f'stroke="{SHADE}" stroke-width="2"') + circ(0, 0, 9, GOLDD)
    reel += ''.join(f'<path d="M0-3.5V-26" stroke="{GOLDD}" stroke-width="3" transform="rotate({q})"/>' for q in (0, 120, 240)) + circ(0, 0, 4, INK)
    o += line(f'M-104 {d - 4}H-60', '#fff', 6) + line(f'M22 {d - 4}h30q14 0 14-9t-10-9t-9 8', '#fff', 6)
    o += g(reel, -104, d - 30, 'spin') + rect(-109, d - 30, 10, 30, GOLDD, 2)
    o += p(f'M-64 {d}v-11q0-6 6-6h82q6 0 6 6v11z', TEAL) + rect(-58, d - 5, 82, 5, '#0f4c49')
    o += rect(-46, d - 32, 13, 16, GOLD, 2) + rect(-17, d - 32, 13, 16, GOLD, 2) + rect(-49, d - 35, 48, 5, GOLDD, 2)
    o += line(f'M4 {d - 20}L40 {d - 30}', GOLDD, 5) + circ(41, d - 31, 6.5, INK)
    o += p(f'M88 {d}h26l3-26h-32z', '#fff') + line(f'M116 {d - 20}q14 0 10 9q-3 6-11 5', '#fff', 4) + p(f'M88.5 {d - 22}h25.500l.5-4h-26.500z', WOODD)
    o += line(f'M96 {d - 32}q-5-6 0-11t0-11M106 {d - 32}q-5-6 0-11t0-11', '#fff', 2.5, 'class="glow"')
    return o, ('spin', 'mark', 'glow')


def room_plan(w, h):
    a = w / 2
    o = rect(-a - 30, 0, w + 60, h, '#bfe1df') + rect(-a - 30, h - 58, w + 60, 58, '#8fc7c2') + line(f'M-{a + 30} {h - 58}h{w + 60}', '#6fb0aa', 3)
    bw, by, hour = 270, 14, 46
    x0 = -bw / 2
    bh = 42 + hour * 4.45
    o += rect(x0 + 5, by + 6, bw, bh, '#7db7b2', 8) + rect(x0, by, bw, bh, WOOD, 8) + rect(x0 + 7, by + 7, bw - 14, bh - 14, '#fff', 3)
    o += t(x0 + 18, by + 27, '周五 Friday', 14, 'b')
    gx, gw, top = x0 + 62, bw - 78, by + 40
    Y = lambda hh, mm: top + (hh - 13 + mm / 60) * hour
    for hh in range(13, 18):
        o += line(f'M{gx} {Y(hh, 0):.1f}h{gw}', '#dfe9e6', 1.5) + t(gx - 8, Y(hh, 0) + 4.8, f'{hh}:00', 13, 'm', MUTE, 'e')

    def slot(a1, b1, fill, s1, s2, ink, cls=''):
        y1, y2 = Y(*a1), Y(*b1)
        body = rect(0, 0, gw, y2 - y1, fill, 4)
        if fill == 'busy':
            body = rect(0, 0, gw, y2 - y1, '#d5e3e0', 4) + rect(0, 0, gw, y2 - y1, 'url(#hatch)', 4, 'opacity=".45"')
        base = (y2 - y1) / 2 + 5
        lab = t(10, base, s1, 13.5, 'b', ink)
        lab += t(10 + width(s1, 13.5, 'b') + 7, base, s2, 13, 'm', ink)
        return g(body + lab, gx, y1, cls)
    o += slot((13, 30), (14, 20), 'busy', '会议', 'Meeting', INK) + slot((15, 30), (16, 0), 'busy', '会议', 'Meeting', INK)
    board = clip_id('board', f'M{gx - 2} {top - 6}h{gw + 4}v{hour * 4.3}h-{gw + 4}z')
    o += board + '<g clip-path="url(#board)">' + slot((14, 30), (15, 15), CORALD, '核对退货明细', 'Check returns', '#fff', 'slot') + slot((16, 10), (16, 40), GOLD, '整理周报', 'Weekly report', INK, 'slot2') + '</g>'
    due = '截止 Due'
    o += line(f'M{gx} {Y(17, 0):.1f}h{gw}', CORAL, 2.5, 'stroke-dasharray="1 6"')
    dw = width(due, 13, 'b') + 14
    o += rect(gx + gw - dw, Y(17, 0) - 10, dw, 20, '#fff') + t(gx + gw - 7, Y(17, 0) + 5, due, 13, 'b', CORALD, 'e')
    # Cabinet with a confirm button and a clock.
    d = h - 27
    o += rect(-a - 20, d, w + 40, 8, WOODL) + rect(-a - 20, d + 8, w + 40, 30, WOOD)
    lab = '确认 Confirm'
    lw = width(lab, 14, 'b') + 50
    btn = rect(-lw / 2, -30, lw, 30, '#0f4c49', 15) + rect(-lw / 2, -34, lw, 30, TEAL, 15) + t(-lw / 2 + 34, -14, lab, 14, 'b', '#fff')
    btn += g(line(f'M{-lw / 2 + 14:.1f}-19l5 5l9-10', GOLD, 3.2), 0, 0, 'ok')
    o += g(btn, 0, d - 1)
    o += p(f'M-{a - 34} {d}v-7h30v7z', INK) + g(circ(0, 0, 17, GOLDD) + circ(0, 0, 13, '#fff') + line('M0 0V-8M0 0h6', INK, 2.4), -a + 49, d - 22)
    o += p(f'M{a - 62} {d}l4-20h24l4 20z', CORAL) + p(f'M{a - 46} {d - 20}q-19-4-15-22q14 2 15 22q-3-22 11-29q8 17-11 29q6-14 20-12q-2 12-20 12z', '#3f9c78')
    return o, ('slot',)


def room_notes(w, h):
    a = w / 2
    o = rect(-a - 30, 0, w + 60, h, '#fbd9c4')
    # Exactly one hundred spines, coloured by the real topic counts.
    rnd = Random(7)
    order = [c for n, c in BOOKS for _ in range(n)]
    pulled = 38 + 22 + 6
    x0, step, rows = -143, 11.45, 4
    top, rh = 12, 37
    o += rect(x0 - 9, top - 5, step * 25 + 18, rh * rows + 12, WOODD, 4) + rect(x0 - 2, top, step * 25 + 4, rh * rows, '#70401f')
    for i, col in enumerate(order):
        r, c = divmod(i, 25)
        hh = rnd.choice((27, 29, 31, 25, 30))
        x, y = x0 + c * step, top + (r + 1) * rh - 4 - hh
        if i == pulled:
            o += rect(x + .7, y, step - 1.4, hh, '#4d2a13', 1)
            continue
        b = rect(x + .7, y, step - 1.4, hh, col, 1)
        b += rect(x + .7, y + rnd.choice((5, 7)), step - 1.4, 2.5, '#fff' if col != GOLD else WOODD, 0, 'opacity=".6"')
        o += b
    for r in range(rows):
        o += rect(x0 - 2, top + (r + 1) * rh - 4, step * 25 + 4, 4, WOODL)
    # Desk.
    d = h - 34
    o += rect(-a - 20, d, w + 40, 9, WOODL) + rect(-a - 20, d + 9, w + 40, 40, WOOD) + rect(-a - 20, d + 9, w + 40, 6, WOODD)
    # The note that was pulled out, open at the cited line.
    ny = top + rows * rh + 18
    note = rect(4, 5, 142, d - ny - 5, '#d9a488', 4, 'opacity=".6"') + rect(0, 0, 142, d - ny, '#fff', 4) + rect(0, 0, 7, d - ny, GOLD, 2)
    note += t(18, 21, '原文 Source', 13, 'b', TEAL)
    note += g(rect(0, 0, width('返工率达到 12.5%', 14, 'b') + 2, 8, '#ffdc83'), 17, 36, 'mark')
    for k, s in enumerate(('返工率达到 12.5%', '就打平，再高就', '更贵。')):
        note += t(18, 42 + k * 19, s, 14, 'b' if k == 0 else 'm')
    o += g(note, -a + 9, ny, 'pull')
    # Typewriter with the checked draft.
    tx = a - 82
    o += g(rect(-66, 5, 140, 110, '#d9a488', 3, 'opacity=".6"') + rect(-70, 0, 140, 110, '#fff', 3)
           + t(-59, 19, '草稿 Draft', 13, 'b', TEAL) + ''.join(t(-59, 37 + k * 17, s, 13, 'm') for k, s in enumerate(('研发，今天先不发布，', '测试还剩 3 组，', '请明天 10 点前给结', '果。'))), tx, ny - 10)
    ty = d
    o += p(f'M{tx - 74} {ty}l6-24h136l6 24z', TEAL) + rect(tx - 76, ty - 32, 152, 11, INK, 5) + circ(tx - 78, ty - 26.5, 7, GOLDD) + circ(tx + 78, ty - 26.5, 7, GOLDD)
    o += ''.join(circ(tx - 48 + k * 12, ty - 14, 3.6, CREAM) for k in range(9)) + ''.join(circ(tx - 42 + k * 12, ty - 5.5, 3.6, CREAM) for k in range(8))
    return o, ('mark', 'pull')


def gear(r, teeth, fill):
    d = []
    for i in range(teeth):
        q = 2 * math.pi / teeth
        for f, rr in ((-.30, r), (-.18, r + 6), (.18, r + 6), (.30, r)):
            ang = (i + f) * q
            d.append(f'{rr * math.cos(ang):.1f} {rr * math.sin(ang):.1f}')
    return p('M' + 'L'.join(d) + 'z', fill) + circ(0, 0, r * .62, '#123f45') + ''.join(
        f'<path d="M0 0V-{r * .8:.1f}" stroke="{fill}" stroke-width="5" transform="rotate({k * 90})"/>' for k in range(4)) + circ(0, 0, r * .26, fill)


def room_engine(w, h):
    a = w / 2
    o = rect(-a - 30, 0, w + 60, h, '#1c5257') + rect(-a - 30, h - 40, w + 60, 40, '#123f45')
    o += ''.join(rect(-200 + (k % 9) * 48 + (24 if k // 9 % 2 else 0), 6 + (k // 9) * 26, 44, 22, '#225c61', 2) for k in range(90) if 6 + (k // 9) * 26 < h - 44)
    gx = (-w * .325, 0, w * .325)
    # Pipes from the boiler to each gauge.
    for x in gx:
        o += line(f'M{x:.0f} 150V{h - 104}', '#a8651f', 11) + line(f'M{x:.0f} 150V{h - 104}', GOLDD, 7)
    o += line(f'M{gx[0]:.0f} {h - 104}H{gx[2]:.0f}', '#a8651f', 11) + line(f'M{gx[0]:.0f} {h - 104}H{gx[2]:.0f}', GOLDD, 7)
    data = (('意图', 'Intent', 37, 40), ('先后', 'Order', 21, 24), ('写作', 'Writing', 26, 32))
    r = 43
    for x, (zh, en, hit, total) in zip(gx, data):
        frac = hit / total
        ang = -120 + 240 * frac

        def arc(f0, f1, rr):
            q0, q1 = (math.radians(-210 + 240 * f) for f in (f0, f1))
            return f'M{rr * math.cos(q0):.1f} {rr * math.sin(q0):.1f}A{rr} {rr} 0 {int(240 * (f1 - f0) > 180)} 1 {rr * math.cos(q1):.1f} {rr * math.sin(q1):.1f}'
        dial = circ(0, 3, r + 6, '#0d3337') + circ(0, 0, r + 6, GOLDD) + circ(0, 0, r, '#fff')
        dial += f'<path d="{arc(0, 1, 34)}" fill="none" stroke="#dfe9e6" stroke-width="7"/><path d="{arc(0, frac, 34)}" fill="none" stroke="{CORAL}" stroke-width="7"/>'
        dial += f'<g transform="rotate({ang:.1f})"><g class="need">' + p('M-3 5L0-31L3 5z', INK) + '</g></g>' + circ(0, 0, 5.5, INK)
        dial += t(0, 30, f'{hit}/{total}', 15, 'k', INK, 'm')
        o += g(dial, x, 62)
        o += rect(x - 46, 120, 92, 42, '#123f45', 5) + t(x, 137, zh, 15, 'b', '#fff', 'm') + t(x, 154, en, 13, 'm', '#cfe6e2', 'm')
    # The frozen base model as the boiler.
    by, bh = h - 96, 60
    o += rect(-a + 74, by + 5, w - 148, bh, '#0d3337', 28) + rect(-a + 74, by, w - 148, bh, '#5fb0b8', 28) + rect(-a + 98, by + 6, w - 196, 9, '#a5d9dc', 4.5)
    o += ''.join(rect(x, by, 5, bh, '#3b8c95') for x in (-a + 90, a - 95))
    o += t(0, by + 34, 'Qwen3 0.6B', 18, 'k', INK, 'm') + t(0, by + 51, '底座冻结 frozen base', 13, 'b', INK, 'm')
    o += rect(-a + 94, by + bh, 14, 14, '#0d3337') + rect(a - 108, by + bh, 14, 14, '#0d3337')
    o += g(gear(23, 10, CORAL), -a + 40, h - 66, 'spin') + g(gear(23, 10, GOLD), a - 40, h - 66, 'back')
    o += rect(-a - 20, h - 22, w + 40, 24, '#0d3337')
    return o, ('need', 'spin', 'back')


ROOMS = {'listen': room_listen, 'plan': room_plan, 'notes': room_notes, 'engine': room_engine}

# ---------------------------------------------------------------- exterior


def lantern(cx, top):
    """Lantern room; the lamp sits 118 below `top`, the gallery floor 172 below."""
    o = line('M0 0V34', INK, 4) + circ(0, 2, 6, GOLD) + p('M0 10l26 6l-26 8z', CORAL)
    o += p('M-62 78C-58 46-26 30 0 30S58 46 62 78z', CORAL) + p('M10 31C36 34 58 50 62 78H34C34 58 26 40 10 31z', CORALD) + p('M-46 72C-42 54-28 42-12 38C-26 50-30 60-32 72z', '#f08a6d')
    o += rect(-68, 78, 136, 10, INK, 3)
    o += rect(-52, 88, 104, 64, '#fff3c4') + g(p('M-15-27h30q8 27 0 54h-30q-8-27 0-54z', GOLD) + ''.join(line(f'M-{16 + 3 * (1 - abs(k) / 3):.0f} {k * 8}h{2 * (16 + 3 * (1 - abs(k) / 3)):.0f}', '#fff', 2) for k in range(-2, 3)), 0, 120, 'glow')
    o += ''.join(rect(x, 88, 5, 64, INK) for x in (-52, -28.5, 23.5, 47))
    o += rect(-62, 150, 124, 10, INK, 2) + rect(-70, 158, 140, 16, CREAM) + rect(20, 158, 50, 16, SHADE)
    # Gallery rail, cat, floor and brackets.
    o += ''.join(rect(x - 1.5, 142, 3, 32, INK) for x in range(-124, 125, 16) if abs(x) > 60) + rect(-128, 139, 62, 5, INK, 2) + rect(66, 139, 62, 5, INK, 2)
    cat = p('M-9 0C-11-14-7-19-4-22L-5-33L0-29h6l5-4l-1 12C15-15 13-4 12 0z', INK) + g(line('M0 0C-12 2-15-8-9-14', INK, 4), -8, -3, 'tail') + circ(1, -23, 1.5, GOLD) + circ(6.5, -23, 1.5, GOLD)
    o += g(cat, 96, 139)
    o += rect(-136, 172, 272, 12, INK, 3) + rect(-136, 172, 272, 4, '#335a60', 2)
    o += p('M-122 184H122C112 200 106 204 104 214H-104C-106 204-112 200-122 184z', SHADE) + p('M30 184H122C112 200 106 204 104 214H40z', '#d3c5aa')
    return g(o, cx, top)


def window(x, y, s=1):
    return g(p('M-15 22V-6a15 15 0 0 1 30 0V22z', INK) + p('M-10 18V-6a10 10 0 0 1 20 0V18z', '#8fd0da') + p('M-10 18V-6a10 10 0 0 1 8-9.800V18z', '#c4e8ec') + rect(-19, 21, 38, 6, SHADE, 2), x, y, s=s)


def wave(x0, x1, y, amp=5, step=26):
    n = int((x1 - x0) / step) + 3
    return f'M{x0 - step} {y}' + ''.join(f'q{step / 2:g} {-amp * 2 if k % 2 else amp * 2:g} {step:g} 0' for k in range(n))


def crest(x, y, color='#fff', o=.75):
    return line(f'M{x - 34} {y}q8.5-7 17 0t17 0t17 0t17 0', color, 2.6, f'opacity="{o}"')


def rocks(cx, y, s=1):
    o = p('M-230 60C-218 26-196 30-184 8C-170-12-146-8-134-22H140C156-14 168-16 180 4C196 14 214 24 226 60z', '#6d7f7c')
    o += p('M-230 60C-218 26-196 30-184 8C-172 14-160 26-166 60zM-60 60C-52 20-20 26-6-4C20 10 40 20 44 60zM120 60C124 30 148 22 160-6C178 4 196 20 226 60z', '#51625f')
    o += p('M-184 8C-170-12-146-8-134-22H-60C-90-12-120-6-140 4C-156 12-170 10-184 8z', '#93a39e')
    return g(o, cx, y, s=s)


def door(cx, y):
    """Arched door, bottom centre at (cx, y)."""
    o = p('M-47 0V-72a47 47 0 0 1 94 0V0z', SHADE) + p('M-38 0V-72a38 38 0 0 1 76 0V0z', TEAL) + p('M0 0V-110a38 38 0 0 1 38 38V0z', '#0f4c49')
    o += line('M-19 0V-104M0 0V-110M19 0V-104', '#0b3d3b', 2) + rect(-38, -84, 24, 6, INK, 2) + rect(-38, -26, 24, 6, INK, 2)
    o += line('M8-48v-8a9 9 0 0 1 18 0v8', INK, 4.5) + rect(3, -49, 28, 23, GOLD, 4) + rect(3, -33, 28, 7, GOLDD, 3) + circ(17, -40, 3.2, INK) + line('M17-39v6', INK, 2.6)
    o += rect(-58, 0, 116, 9, '#cfd8d4') + rect(-70, 9, 140, 9, '#b4c1bc')
    return g(o, cx, y)


def boat(kind):
    """Return a small picture whose waterline is y = 0."""
    if kind == 'cargo':
        cols = ((-84, 2, CORAL), (-58, 3, GOLD), (-32, 1, '#fff'), (-6, 4, CORAL), (20, 2, GOLD))
        o = ''.join(rect(x, -12 - (k + 1) * 14, 24, 13, c if k % 2 == 0 else '#8fd0da', 1.5) for x, n, c in cols for k in range(n))
        o += rect(54, -52, 32, 42, '#fff') + rect(48, -58, 44, 8, INK, 2) + rect(59, -46, 9, 8, TEAL) + rect(72, -46, 9, 8, TEAL) + rect(66, -76, 10, 20, CORAL) + rect(66, -76, 10, 5, INK)
        return o + p('M-106-14H104L92 14H-88z', INK) + p('M-98 2H98L92 14H-88z', CORALD)
    if kind == 'crew':
        o = ''
        for x, c in ((-46, CORAL), (0, GOLD), (46, '#fff')):
            o += line(f'M{x + 8}-20L{x + 40} 12', WOODL, 4) + p(f'M{x - 11}-8q0-26 11-26t11 26z', c) + circ(x, -42, 8.5, '#f2c39c') + p(f'M{x - 9}-43a9 9 0 0 1 18 0z', INK) + p(f'M{x + 37} 9l10 3l-2 7l-10-4z', WOODL)
        return o + p('M-100-14Q0-2 100-14Q84 12 54 12H-54Q-84 12-100-14z', WOOD) + p('M-93-4Q0 6 93-4Q80 12 54 12H-54Q-80 12-93-4z', WOODD)
    if kind == 'dojo':
        o = rect(-3, -92, 5, 86, WOODD) + p('M4-90C44-70 58-42 60-16H4z', '#fff') + p('M-6-82C-30-60-40-36-42-16H-6z', GOLD)
        o += g(rect(-12, -12, 24, 24, CORAL, 2) + line('M-12-6h-4M-12 6h-4M12-6h4M12 6h4M-6-12v-4M6-12v-4M-6 12v4M6 12v4', INK, 2.4), 28, -39).replace('<g transform="', '<g transform="rotate(9 28 -39) ', 1)
        o += p('M-62-12H70Q60 13 36 13H-34Q-56 13-62-12z', TEAL) + p('M-57 0H64Q55 13 36 13H-34Q-51 13-57 0z', '#0b3d3b')
        return o + circ(-24, -2, 8, 'none', 'stroke="#fff" stroke-width="5"') + circ(-24, -2, 8, 'none', f'stroke="{CORAL}" stroke-width="5" stroke-dasharray="6.3 6.3"')
    if kind == 'speed':
        hull = 'M-66-16H22Q58-14 82-20Q66 12 40 12H-50Q-64 10-66-16z'
        o = g(p(hull, '#fff', 'opacity=".28"') + line(hull, '#fff', 2, 'stroke-dasharray="4 5"'), -64, -2)
        o += g(p(hull, '#fff', 'opacity=".4"') + line(hull, '#fff', 2, 'stroke-dasharray="4 5"'), -34, -1, 'ghost')
        o += p('M-14-16L2-38H30L46-15z', '#8fd0da') + p('M-14-16L2-38H12L6-16z', INK)
        return o + p(hull, CORAL) + p('M-64-3H70Q56 12 40 12H-50Q-61 10-64-3z', CORALD) + line('M-58-10H40', '#fff', 3)
    if kind == 'tug':
        o = p('M-104-12h84v24h-84z', WOODD) + rect(-86, -46, 34, 34, WOODL, 2) + line('M-83-43l28 28M-55-43l-28 28', WOODD, 3) + rect(-86, -46, 34, 34, 'none', 2, f'stroke="{WOODD}" stroke-width="3"')
        o += rect(18, -46, 38, 34, '#fff') + rect(12, -53, 50, 8, CORAL, 2) + rect(24, -39, 11, 11, TEAL) + rect(40, -39, 11, 11, TEAL) + rect(66, -40, 12, 28, INK) + rect(66, -34, 12, 5, GOLD)
        return o + p('M-14-16H92Q88 13 70 13H-2Q-14 8-14-16z', TEAL) + p('M-14-2H89Q84 13 70 13H-2Q-11 9-14-2z', '#0b3d3b') + circ(-17, -4, 6, INK)
    # The crab brings back finished work.
    o = p('M-92 20C-84-4-58-10-34-14C-6-20 28-18 50-10C74-4 86 4 92 20z', '#51625f') + p('M-92 20C-84-4-58-10-34-14C-14-18 4-18 14-16C-10-8-40 0-52 20z', '#7b8d88')
    legs = ''.join(line(f'M{s * 24} {-28 + k * 5}q{s * 16}-3 {s * 20} {12 - k * 3}', CORALD, 5) for s in (-1, 1) for k in range(3))
    claw = p('M0 4C-15 1-18-15-9-25C-8-18-4-15 0-16C1-22 6-25 11-25C17-14 11 3 0 4z', CORAL)
    paper = rect(-13, -52, 26, 32, '#fff', 2) + line('M-7-44H7M-7-38H7M-7-32H2', '#9db8b5', 2.4)
    o += legs + line('M-26-34L-46-50', CORALD, 7) + line('M26-34L46-50', CORALD, 7)
    o += g(paper + claw, -50, -50) + g(paper + line('M-6-34l5 5l8-10', TEAL, 3.4) + claw, 50, -50, 'claw')
    o += p('M-36-28C-36-50-18-56 0-56S36-50 36-28C36-14 18-10 0-10S-36-14-36-28z', CORAL) + p('M-32-22C-20-14 20-14 32-22C28-12 14-10 0-10S-28-12-32-22z', CORALD)
    o += line('M-10-54V-64M10-54V-64', CORALD, 4) + circ(-10, -66, 6, '#fff') + circ(10, -66, 6, '#fff') + circ(-9, -66, 3, INK) + circ(11, -66, 3, INK) + line('M-7-32q7 6 14 0', INK, 2.6)
    return o

# ---------------------------------------------------------------- wide page, 846 across


def document(name, w, h, body, css=(), defs=(), alt='', top=False, bottom=False, sea=0, end=0):
    style = '@media(prefers-reduced-motion:reduce){*{animation:none!important}}'
    d = ''.join(DEFS[k].format(sea=sea, end=end) if k in ('sky', 'sea') else DEFS[k] for k in defs)
    r = 14
    if top or bottom:
        d += f'<clipPath id="page"><rect x="0" y="{0 if top else -40}" width="{w}" height="{h + 40}" rx="{r}"/></clipPath>'
        body = f'<g clip-path="url(#page)">{body}</g>'
    body, letters = settle(body)
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h:g}" width="{w}" height="{h:g}" preserveAspectRatio="xMidYMid slice" role="img"><title>{alt}</title>'
           f'<style>{"".join(CSS[c] for c in dict.fromkeys(css))}{style}</style><defs>{d}{letters}</defs>{body}</svg>\n')
    (HERE / f'{name}.svg').write_text(svg, encoding='utf-8')
    return len(svg)


W, CX, TX = 846, 636, 26
HERO, ROOM, DOOR, HEAD, ROW = 540, 344, 372, 66, 126
Y_ROOM = {k: HERO + i * ROOM for i, k in enumerate(ROOMS)}
Y_DOOR = HERO + 4 * ROOM
Y_HEAD = Y_DOOR + DOOR
Y_FLEET = Y_HEAD + HEAD
END = Y_FLEET + ROW * len(FLEET)
SEA = Y_DOOR + 262


def half(y):
    if y < HERO:
        k = max(0, (y - 256) / (HERO - 256))
        return 104 + 50 * k ** 1.7
    return 156 + (y - HERO) * .0245


def tower_side(y0, y1, step=12):
    ys = [y0 + (y1 - y0) * i / step for i in range(step + 1)]
    return ('M' + 'L'.join(f'{CX - half(y):.1f} {y:.1f}' for y in ys) + 'L'
            + 'L'.join(f'{CX + half(y):.1f} {y:.1f}' for y in reversed(ys)) + 'z')


def shade_side(y0, y1, step=12):
    ys = [y0 + (y1 - y0) * i / step for i in range(step + 1)]
    return ('M' + 'L'.join(f'{CX + half(y) * .42:.1f} {y:.1f}' for y in ys) + 'L'
            + 'L'.join(f'{CX + half(y):.1f} {y:.1f}' for y in reversed(ys)) + 'z')


_r = Random(21)
_EDGE = []
_y = -10
while _y < SEA + 6:
    _EDGE.append((448 + _r.uniform(-10, 8), _y, _r.uniform(18, 34)))
    _y += _r.uniform(24, 38)


def paper(y0, h):
    """White page, a column of sky and the cloud edge between them."""
    o = rect(-2, y0 - 2, W + 4, h + 4, '#fff') + rect(446, y0 - 2, W, h + 4, 'url(#sky)')
    return o + ''.join(circ(x, y, r, '#fff') for x, y, r in _EDGE if y0 - 40 < y < y0 + h + 40)


def slab(y):
    k = half(y) + 9
    return rect(CX - k, y - 17, 2 * k, 17, INK, 2) + rect(CX - k, y - 17, 2 * k, 5, '#335a60', 2)


def wide_hero(alt):
    o = paper(0, HERO) + circ(738, 118, 62, '#ffd873') + cloud(790, 196, .8, '#fff', 'drift') + cloud(520, 84, .62, '#fff', 'drift')
    lamp_y = 160
    o += g(p('M0-9L-660-118V118L0 9z', 'url(#ray)'), CX, lamp_y, 'beam')
    for y0, y1, c, s in ((254, 344, CORAL, CORALD), (344, 440, CREAM, SHADE), (440, 526, CORAL, CORALD)):
        o += p(tower_side(y0, y1), c) + p(shade_side(y0, y1), s)
    o += window(CX - 40, 380) + window(CX + 34, 480, .9)
    o += lantern(CX, 42) + rect(CX - half(HERO) - 9, HERO - 17, 2 * half(HERO) + 18, 19, INK, 2) + rect(CX - half(HERO) - 9, HERO - 17, 2 * half(HERO) + 18, 5, '#335a60', 2)
    o += gull(508, 292, 1, 'fly') + gull(484, 330, .75, 'fly') + gull(800, 316, .85, 'fly')
    c = Column(TX, 62, 400)
    c.add('Akuya 的个人 Agent', 17, 'b', TEAL).add('Akuya’s personal agent', 15, 'm', MUTE, 1.4)
    size = 92 * 388 / width('Daymark', 92, 'k')
    o += c.svg() + t(TX - 5, 212, 'Daymark', size, 'k', INK)
    c = Column(TX, 234, 390)
    c.add('排日程、查笔记、写消息，', 26, 'k', INK, 1.42).add('都在我自己的电脑上完成。', 26, 'k', INK, 1.42)
    c.add(WORDS['hero']['en'][0], 17, 'm', INK, 1.45, 8)
    b = c.y + 22
    o += c.svg() + cta(TX, b)
    o += t(TX, b + 76, '网页版无需安装，不含模型，界面为中文。', 14, 'm', MUTE) + t(TX, b + 97, 'No install, no model, interface in Chinese.', 14, 'm', MUTE)
    return document('hero', W, HERO, o, ('beam', 'glow', 'drift', 'fly', 'tail'), ('sky', 'ray'), alt, top=True, sea=SEA)


def cta(x, y):
    a, b = '打开网页版', 'Open the web version'
    wa = width(a, 17, 'b')
    wb = width(b, 15, 'b')
    total = wa + wb + 74
    o = rect(x, y, total, 48, INK, 10) + t(x + 20, y + 30, a, 17, 'b', '#fff') + t(x + 31 + wa, y + 29.5, b, 15, 'b', '#ffe3a0')
    ax = x + 42 + wa + wb
    return o + line(f'M{ax:.1f} {y + 29}l10-10m-8 0h8v8', '#ffe3a0', 2.4)


def words(col, key, link=True, big=(27, 18, 16, 15, 13.5)):
    d = WORDS[key]
    s1, s2, s3, s4, s5 = big
    col.add(d['title'][0], s1, 'k', INK, 1.35).add(d['title'][1], s2, 'b', TEAL, 1.4)
    if 'facts' in d:
        col.y += 12
        for zh, en in d['facts']:
            col.y += 6
            y = col.y
            col.out.append(circ(col.x + 10, y + 13, 10, TEAL) + line(f'M{col.x + 5.5} {y + 13}l3.5 4l6-8', '#fff', 2.4))
            col.x += 32
            col.limit -= 32
            col.add(zh, s3, 'b', INK, 1.5).add(en, s4 - .5, 'm', MUTE, 1.4)
            col.x -= 32
            col.limit += 32
    else:
        for s in d['zh']:
            col.add(s, s3, 'm', INK, 1.6, 10)
        for s in d['en']:
            col.add(s, s4, 'm', INK, 1.45, 8)
        col.y += 8
        for s in d['note']:
            col.add(s, s5, 'm', MUTE, 1.42)
    return col.link('源码 Source · ' + d['link'] if d['link'] != 'README.md' else '说明 Read more · README', 10)


def wide_room(key, alt):
    y0, y1 = Y_ROOM[key], Y_ROOM[key] + ROOM
    i = list(ROOMS).index(key)
    wall, side = ((CREAM, SHADE), (CORAL, CORALD))[i % 2]
    o = paper(y0, ROOM)
    if i in (0, 2):
        o += cloud(500, y0 + 120, .55, '#fff', 'drift') + gull(822, y0 + 90, .8)
    else:
        o += cloud(818, y0 + 210, .6, '#fff', 'drift')
    o += p(tower_side(y0, y1), wall) + p(shade_side(y0, y1), side)
    inner = [f'{CX + s * (half(y) - 13):.1f} {y}' for s, y in ((-1, y0), (1, y0), (1, y1 - 17), (-1, y1 - 17))]
    w = 2 * (half(y0) - 13)
    art, css = ROOMS[key](w, ROOM - 17)
    o += f'<g clip-path="url(#room)">{g(art, CX, y0)}' + rect(CX - 220, y0, 440, 7, INK, 0, 'opacity=".16"') + '</g>' + slab(y1)
    if y1 < Y_DOOR:
        pass
    col = words(Column(TX, 0, 392), key)
    dy = y0 + (ROOM - col.y) / 2 - 2
    if col.y > ROOM - 8:
        raise SystemExit(f'{key}: text is {col.y:.0f} tall, room is {ROOM}')
    o += g(col.svg(), 0, dy)
    defs = ('sky', 'hatch') if key == 'plan' else ('sky',)
    body = f'<defs>{clip_id("room", "M" + "L".join(inner) + "z")}</defs>' + g(o, 0, -y0)
    return document(key, W, ROOM, body, css + ('drift',), defs, alt, sea=SEA)


def sea_wide(y0, h):
    """Water fills the right column; its left edge is a shoreline on the white page."""
    a, b = max(SEA, y0 - 6), min(END + 4, y0 + h + 6)
    edge = 'L'.join(f'{shore(y):.1f} {y}' for y in range(b, a - 1, -4))
    return p(f'M{W + 4} {a}V{b}L{edge}z', 'url(#sea)')


def shore(y):
    return 441 + 9 * math.sin(y / 31) + 4 * math.sin(y / 14 + 1)


def wide_door(alt):
    y0 = Y_DOOR
    o = paper(y0, DOOR) + rect(-2, SEA, 460, 200, '#fff') + sea_wide(y0, DOOR)
    foot = y0 + 300
    o += p(tower_side(y0, foot), CREAM) + p(shade_side(y0, foot), SHADE)
    o += p(tower_side(foot - 62, foot), CORAL) + p(shade_side(foot - 62, foot), CORALD)
    o += window(CX - 118, y0 + 92) + window(CX + 118, y0 + 92)
    plate = '127.0.0.1:6491'
    pw = width(plate, 20, 'k') + 34
    o += rect(CX - pw / 2, y0 + 30, pw, 38, INK, 6) + rect(CX - pw / 2 + 3, y0 + 33, pw - 6, 32, 'none', 4, f'stroke="{GOLD}" stroke-width="1.6"') + t(CX, y0 + 56.5, plate, 20, 'k', '#fff', 'm')
    o += circ(CX, y0 + 90, 13, '#fff0b8', 'class="glow"') + rect(CX - 8, y0 + 78, 16, 22, GOLD, 5)
    o += rocks(CX, foot + 18, .86) + door(CX, foot + 2)
    surf = foot + 46
    o += '<g clip-path="url(#surf)">' + p(wave(430, W + 40, surf, 4, 23) + f'V{Y_HEAD + 4}H400z', 'url(#sea)')
    o += g(line(wave(430, W + 40, surf, 4, 23), '#fff', 3), 0, 0, 'swell') + '</g>'
    edge = 'L'.join(f'{shore(y):.1f} {y}' for y in range(Y_HEAD + 6, y0 + 200, -4))
    o += clip_id('surf', f'M{W + 4} {y0 + 200}V{Y_HEAD + 6}L{edge}z')
    col = words(Column(TX, 0, 400), 'door')
    o += g(col.svg(), 0, y0 + 26)
    return document('door', W, DOOR, g(o, 0, -y0), ('glow', 'swell'), ('sky', 'sea'), alt, sea=SEA, end=END)


def wide_head(alt):
    y0 = Y_HEAD
    o = rect(-2, y0 - 2, W + 4, HEAD + 4, '#fff') + sea_wide(y0, HEAD) + crest(560, y0 + 30, o=.55) + crest(742, y0 + 44, o=.5)
    o += t(TX, y0 + 40, '其他项目', 27, 'k') + t(TX + width('其他项目', 27, 'k') + 14, y0 + 39, 'Other projects', 18, 'b', TEAL)
    return document('fleet', W, HEAD, g(o, 0, -y0), (), ('sea',), alt, sea=SEA, end=END)


def wide_row(i, alt):
    f, y0 = FLEET[i], Y_FLEET + i * ROW
    o = rect(-2, y0 - 2, W + 4, ROW + 4, '#fff') + sea_wide(y0, ROW)
    bx = 640 + (-34, 28, -16, 40, 0, 18)[i]
    wy = y0 + 92
    o += crest(max(bx - 128, 500), wy - 30, o=.45) + crest(bx + 140, wy - 44, o=.45)
    o += g(boat(f['boat']), bx, wy + (4 if f['boat'] == 'crab' else 0), 'bob' if f['boat'] != 'crab' else '', .9 if f['boat'] in ('crab', 'dojo') else 1)
    o += g(line(wave(484, W + 60, wy + 13, 3.4, 23), '#fff', 2.6, 'opacity=".8"'), 0, 0, 'swell')
    c = Column(TX, y0, 392)
    c.add(f['name'], 20, 'k', INK, 1.4).add(f['zh'], 14.5, 'm', INK, 1.5, 1).add(f['en'], 13.5, 'm', MUTE, 1.38, 2)
    if c.y - y0 > ROW:
        raise SystemExit(f'{f["key"]}: text is {c.y - y0:.0f} tall, row is {ROW}')
    ax = TX + width(f['name'], 20, 'k') + 10
    o += c.svg() + line(f'M{ax:.1f} {y0 + 20}l8-8m-7 0h7v7', TEAL, 2.2)
    return document(f['key'], W, ROW, g(o, 0, -y0), ('bob', 'swell', 'ghost', 'claw'), ('sea',), alt, bottom=i == len(FLEET) - 1, sea=SEA, end=END)

# ---------------------------------------------------------------- phone page, 390 across


PW, PC, PH, PX, PL = 390, 195, 183, 28, 334
BIG = (26, 18, 17, 16, 14.5)


def phone_wall(y, h, coral=False):
    a, b = (CORAL, CORALD) if coral else ('#fff', '#efe7d7')
    o = rect(-2, y, PW + 4, h, '#bfe2e8') + rect(PC - PH, y, 2 * PH, h, a) + rect(PC + PH - (12 if coral else 5), y, 12 if coral else 5, h, b)
    return o


def phone_slab(y):
    return rect(0, y - 12, PW, 12, INK, 2) + rect(0, y - 12, PW, 4, '#335a60', 2)


def phone_hero(alt):
    c = Column(PX, 330, PL)
    c.add('Akuya 的个人 Agent', 17, 'b', TEAL).add('Akuya’s personal agent', 16, 'm', MUTE, 1.4)
    size = 80 * 330 / width('Daymark', 80, 'k')
    c.y += size * .98
    c.out.append(t(PX - 4, c.y - 6, 'Daymark', size, 'k'))
    c.y += 8
    c.add('排日程、查笔记、写消息，', 26, 'k', INK, 1.42).add('都在我自己的电脑上完成。', 26, 'k', INK, 1.42)
    c.add(WORDS['hero']['en'][0], 17, 'm', INK, 1.45, 8)
    b = c.y + 20
    h = round(b + 126)
    o = rect(-2, -2, PW + 4, h, '#bfe2e8') + circ(318, 108, 46, '#ffd873') + cloud(70, 116, .7, '#fff', 'drift') + cloud(344, 176, .6, '#fff', 'drift')
    o += g(p('M0-8L-300-78V78L0 8z', 'url(#ray)'), PC, 148, 'beam') + gull(58, 214, .9, 'fly') + gull(30, 240, .7, 'fly') + gull(352, 236, .8, 'fly')
    o += p(f'M{PC - 104} 244H{PC + 104}C{PC + 114} 276 {PC + PH - 6} 290 {PC + PH} 318H{PC - PH}C{PC - PH + 6} 290 {PC - 114} 276 {PC - 104} 244z', CORAL)
    o += p(f'M{PC + 44} 244H{PC + 104}C{PC + 114} 276 {PC + PH - 6} 290 {PC + PH} 318H{PC + 78}C{PC + 74} 290 {PC + 48} 276 {PC + 44} 244z', CORALD)
    o += phone_wall(318, h - 316) + lantern(PC, 30) + c.svg() + cta(PX, b)
    o += t(PX, b + 74, '无需安装，不含模型，界面为中文。', 14.5, 'm', MUTE) + t(PX, b + 95, 'No install, no model, interface in Chinese.', 14.5, 'm', MUTE)
    o += phone_slab(h)
    return document('hero-phone', PW, h, o, ('beam', 'glow', 'drift', 'fly', 'tail'), ('ray',), alt, top=True)


def phone_room(key, alt):
    c = words(Column(PX, 16, PL), key, big=BIG)
    top = round(c.y + 20)
    w = 2 * (half(Y_ROOM[key]) - 13)
    k = (2 * PH - 24) / w
    rh = (ROOM - 17) * k
    h = round(top + rh + 12)
    art, css = ROOMS[key](w, ROOM - 17)
    o = phone_wall(-2, top + 2) + phone_wall(top, h - top, True) + c.svg()
    o += f'<defs>{clip_id("room", f"M{PC - PH + 12} {top}h{2 * PH - 24}v{rh + 2:.0f}h-{2 * PH - 24}z")}</defs>'
    o += f'<g clip-path="url(#room)">{g(art, PC, top, s=round(k, 4))}</g>' + rect(PC - PH, top - 3, 2 * PH, 6, INK) + phone_slab(h)
    return document(f'{key}-phone', PW, h, o, css, ('hatch',) if key == 'plan' else (), alt)


def phone_door(alt):
    c = words(Column(PX, 16, PL), 'door', big=BIG)
    top = round(c.y + 24)
    foot, h = top + 216, top + 270
    o = phone_wall(-2, foot + 2) + rect(0, foot - 6, PW, 80, '#7cc7c0')
    o += rect(PC - PH, foot - 54, 2 * PH, 54, CORAL) + rect(PC + 90, foot - 54, PH - 90, 54, CORALD) + rect(PC + 90, top - 8, PH - 90, foot - 46 - top, '#efe7d7') + rect(PC - PH, top - 14, 2 * PH, 7, INK)
    plate = '127.0.0.1:6491'
    pw = width(plate, 22, 'k') + 36
    o += rect(PC - pw / 2, top + 4, pw, 42, INK, 6) + rect(PC - pw / 2 + 3, top + 7, pw - 6, 36, 'none', 4, f'stroke="{GOLD}" stroke-width="1.6"') + t(PC, top + 33, plate, 22, 'k', '#fff', 'm')
    o += circ(PC, top + 66, 13, '#fff0b8', 'class="glow"') + rect(PC - 8, top + 55, 16, 22, GOLD, 5) + window(PC - 118, top + 92) + window(PC + 118, top + 92)
    o += rocks(PC, foot + 20, .95) + door(PC, foot + 2) + p(wave(0, PW, foot + 40, 4, 23) + f'V{h + 4}H-30z', '#7cc7c0') + g(line(wave(0, PW + 50, foot + 40, 4, 23), '#fff', 3), 0, 0, 'swell')
    return document('door-phone', PW, h, o + c.svg(), ('glow', 'swell'), (), alt)


def phone_sea(y, h, i):
    """A strip of water that keeps its colour in step with the row above."""
    a = ('#7cc7c0', '#6abab4', '#58aca7', '#479d9a', '#378e8c', '#287e7d', '#1a6e6e', '#135a5c')
    return (f'<linearGradient id="row" x1="0" x2="0" y1="0" y2="1"><stop stop-color="{a[i]}"/><stop offset="1" stop-color="{a[i + 1]}"/></linearGradient>',
            rect(-2, y - 1, PW + 4, h + 2, 'url(#row)'))


def phone_head(alt):
    d, sea = phone_sea(0, 40, 0)
    o = rect(-2, -2, PW + 4, 100, '#fff') + f'<defs>{d}</defs>' + p(wave(0, PW, 22, 5, 26) + f'V-4H-30z', '#7cc7c0')
    o += t(20, 66, '其他项目', 26, 'k') + t(20 + width('其他项目', 26, 'k') + 12, 65, 'Other projects', 18, 'b', TEAL)
    return document('fleet-phone', PW, 82, o, (), (), alt)


def phone_row(i, alt):
    f = FLEET[i]
    c = Column(20, 10, 350)
    c.add(f['name'], 21, 'k', INK, 1.4).add(f['zh'], 16, 'm', INK, 1.5, 2).add(f['en'], 15, 'm', MUTE, 1.4, 4)
    top = round(c.y + 12)
    deep = 36 if f['boat'] == 'crab' else 0
    h = top + 118 + deep
    d, _ = phone_sea(0, 10, i + 1)
    o = f'<defs>{d}</defs>' + rect(-2, -2, PW + 4, h + 4, '#fff')
    wy = top + 92 + deep
    o += p(wave(0, PW, top + (12 if deep else 34), 5, 26) + f'V{h + 4}H-30z', 'url(#row)')
    bx = PC + (-20, 16, -8, 28, 6, 0)[i]
    o += crest(bx - 128, wy - 26, o=.45) + crest(bx + 132, wy - 34, o=.45) + g(boat(f['boat']), bx, wy - 4, 'bob' if f['boat'] != 'crab' else '', .95)
    o += g(line(wave(0, PW + 50, wy + 10, 3.4, 23), '#fff', 2.6, 'opacity=".8"'), 0, 0, 'swell')
    ax = 20 + width(f['name'], 21, 'k') + 10
    o += c.svg() + line(f'M{ax:.1f} 31l8-8m-7 0h7v7', TEAL, 2.2)
    return document(f'{f["key"]}-phone', PW, h, o, ('bob', 'swell', 'ghost', 'claw'), (), alt, bottom=i == len(FLEET) - 1)


# ---------------------------------------------------------------- README block

LOCAL = 'https://github.com/SteinsGatee/agent-learning/blob/main/daymark-local/'
PAGES = 'https://steinsgatee.github.io/'
RAW = 'https://raw.githubusercontent.com/SteinsGatee/SteinsGatee/main/tower/'
LINKS = {
    'hero': PAGES + 'agent-learning/daymark-agent/',
    **{k: LOCAL + WORDS[k]['link'] for k in ROOMS},
    'door': 'https://github.com/SteinsGatee/agent-learning/tree/main/daymark-local#readme',
    'fleet': 'https://github.com/SteinsGatee?tab=repositories',
    'shelf-pilot': PAGES + 'shelf-pilot/',
    'crew-lab': PAGES + 'agent-learning/crew-lab/',
    'agent-dojo': PAGES + 'agent-learning/agent-dojo/',
    'rollback-lab': PAGES + 'rollback-lab/',
    'puzzle-foundry': PAGES + 'puzzle-foundry/',
    'crab': 'https://github.com/SteinsGatee/crab',
}
# Phones, plus tablets where the profile sidebar leaves a narrow column.
NARROW = '(max-width: 560px), (min-width: 768px) and (max-width: 940px)'


def spoken(key):
    if key == 'hero':
        d = WORDS['hero']
        return f"Daymark，Akuya 的个人 Agent。{d['zh'][0]} Daymark, Akuya’s personal agent. {d['en'][0]}"
    if key == 'fleet':
        return '其他项目 Other projects'
    if key in WORDS:
        d = WORDS[key]
        zh = '。'.join(a for a, _ in d['facts']) + '。' if 'facts' in d else ''.join(d['zh'])
        en = '. '.join(b for _, b in d['facts']) + '.' if 'facts' in d else ' '.join(d['en'])
        return f"{d['title'][0]}。{zh} {d['title'][1]}. {en}"
    f = next(f for f in FLEET if f['key'] == key)
    return f"{f['name']}。{f['zh']} {f['en']}"


def readme():
    """Rewrite only the picture block between the two markers."""
    rows = [f'<a href="{url}"><picture><source media="{NARROW}" srcset="{RAW}{key}-phone.svg">'
            f'<img align="top" width="100%" src="{RAW}{key}.svg" alt="{spoken(key)}"></picture></a>' for key, url in LINKS.items()]
    path = HERE.parent / 'README.md'
    text = path.read_text(encoding='utf-8')
    a, b = '<!-- tower -->', '<!-- /tower -->'
    head, rest = text.split(a, 1)
    path.write_text(head + a + '\n<p>\n' + '<br>\n'.join(rows) + '\n</p>\n' + b + rest.split(b, 1)[1], encoding='utf-8')


def main():
    sizes = {'hero': wide_hero('Daymark'), 'hero-phone': phone_hero('Daymark')}
    for key in ROOMS:
        title = ' · '.join(WORDS[key]['title'])
        sizes[key], sizes[key + '-phone'] = wide_room(key, title), phone_room(key, title)
    title = ' · '.join(WORDS['door']['title'])
    sizes['door'], sizes['door-phone'] = wide_door(title), phone_door(title)
    sizes['fleet'], sizes['fleet-phone'] = wide_head('其他项目 · Other projects'), phone_head('其他项目 · Other projects')
    for i, f in enumerate(FLEET):
        sizes[f['key']], sizes[f['key'] + '-phone'] = wide_row(i, f['name']), phone_row(i, f['name'])
    readme()
    for k, v in sizes.items():
        print(f'{k:22}{v / 1024:7.1f} KB')
    print(f'{"total":22}{sum(sizes.values()) / 1024:7.1f} KB, wide page {END} px tall')


if __name__ == '__main__':
    main()
