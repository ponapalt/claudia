"""手描き用の小さな画材箱。曲線、強弱のある線、影つきの面、巻き髪、フリルを SVG の要素にする。"""
import math

LINE = .82  # 線の太さの全体の倍率
warp = [None]  # 点を動かす関数。部品ごとの寸法合わせに使う
pose = [None]  # warp のあとに掛ける関数。体と服をまとめて動かす
out = []
defs = []
_n = [0]


def nid(p='i'):
    _n[0] += 1
    return f'{p}{_n[0]}'


def restart_ids():
    _n[0] = 0


def emit(s):
    out.append(s)


def f(v):
    return f'{v:.1f}'


def mir(pts, cx=500):
    """x = cx を軸に左右反転する。"""
    return [(2 * cx - p[0],) + tuple(p[1:]) for p in pts]


def segs(pts, closed=False):
    """通過点の列を 3 次ベジェの列にする。3 番目の要素が 'c' の点は角。"""
    if warp[0]:
        pts = [tuple(warp[0](q[0], q[1])) + tuple(q[2:]) for q in pts]
    if pose[0]:
        pts = [tuple(pose[0](q[0], q[1])) + tuple(q[2:]) for q in pts]
    n = len(pts)

    def tan(i):
        p = pts[i]
        if len(p) > 2 or (not closed and i in (0, n - 1)):
            return None
        a, b = pts[(i - 1) % n], pts[(i + 1) % n]
        dx, dy = b[0] - a[0], b[1] - a[1]
        d = math.hypot(dx, dy) or 1
        return dx / d, dy / d
    r = []
    for i in range(n if closed else n - 1):
        j = (i + 1) % n
        p, q = pts[i], pts[j]
        l = math.hypot(q[0] - p[0], q[1] - p[1]) * 0.36
        t, u = tan(i), tan(j)
        c2 = (q[0] - u[0] * l, q[1] - u[1] * l) if u else None
        c1 = (p[0] + t[0] * l, p[1] + t[1] * l) if t else None
        if c1 is None:
            g = c2 or q
            c1 = (p[0] + (g[0] - p[0]) * .4, p[1] + (g[1] - p[1]) * .4)
        if c2 is None:
            c2 = (q[0] + (c1[0] - q[0]) * .4, q[1] + (c1[1] - q[1]) * .4)
        r.append((p[:2], c1, c2, q[:2]))
    return r


def sp(pts, closed=True):
    s = segs(pts, closed)
    d = f'M{f(s[0][0][0])} {f(s[0][0][1])}'
    for _, a, b, q in s:
        d += f'C{f(a[0])} {f(a[1])} {f(b[0])} {f(b[1])} {f(q[0])} {f(q[1])}'
    return d + ('Z' if closed else '')


def sample(pts, closed=False, k=14):
    r = []
    sg = segs(pts, closed)
    for p, a, b, q in sg:
        for i in range(k):
            t = i / k
            m = 1 - t
            r.append(tuple(m**3 * p[c] + 3 * m * m * t * a[c] + 3 * m * t * t * b[c] + t**3 * q[c] for c in (0, 1)))
    if not closed:
        r.append(tuple(sg[-1][3]))
    return r


def resample(poly, n):
    """折れ線を等間隔の n+1 点にする。"""
    ds = [0]
    for a, b in zip(poly, poly[1:]):
        ds.append(ds[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    r, j = [], 0
    for i in range(n + 1):
        t = ds[-1] * i / n
        while j < len(ds) - 2 and ds[j + 1] < t:
            j += 1
        u = (t - ds[j]) / ((ds[j + 1] - ds[j]) or 1)
        r.append((poly[j][0] + (poly[j + 1][0] - poly[j][0]) * u, poly[j][1] + (poly[j + 1][1] - poly[j][1]) * u))
    return r


def poly(pts, closed=True):
    return 'M' + 'L'.join(f'{f(x)} {f(y)}' for x, y in pts) + ('Z' if closed else '')


def ink_d(pts, w=3, a=.35, b=.35, raw=False):
    """入りと抜きのある線の輪郭。a, b は細くなる区間の割合。"""
    s = pts if raw else sample(pts)
    n = len(s) - 1
    L, R = [], []
    for i, (x, y) in enumerate(s):
        p, q = s[max(0, i - 1)], s[min(n, i + 1)]
        dx, dy = q[0] - p[0], q[1] - p[1]
        d = math.hypot(dx, dy) or 1
        t = i / n
        k = min(1, t / a if a else 1, (1 - t) / b if b else 1)
        h = w * LINE / 2 * (.12 + .88 * math.sin(k * math.pi / 2))
        L.append((x - dy / d * h, y + dx / d * h))
        R.append((x + dy / d * h, y - dx / d * h))
    return poly(L + R[::-1])


def ink(pts, col, w=3, a=.35, b=.35, op=1, raw=False):
    emit(f'<path d="{ink_d(pts, w, a, b, raw)}" fill="{col}"' + (f' opacity="{op}"' if op < 1 else '') + '/>')


def fill(d, col, op=1, extra=''):
    emit(f'<path d="{d}" fill="{col}"' + (f' opacity="{op}"' if op < 1 else '') + f' {extra}/>')


def grad(stops, x1=0, y1=0, x2=0, y2=1, user=False):
    i = nid('g')
    u = ' gradientUnits="userSpaceOnUse"' if user else ''
    st = ''.join(f'<stop offset="{o}" stop-color="{c}"' + (f' stop-opacity="{p[0]}"' if p else '') + '/>' for o, c, *p in stops)
    defs.append(f'<linearGradient id="{i}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"{u}>{st}</linearGradient>')
    return f'url(#{i})'


def rgrad(stops):
    i = nid('g')
    st = ''.join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{p}"/>' for o, c, p in stops)
    defs.append(f'<radialGradient id="{i}">{st}</radialGradient>')
    return f'url(#{i})'


class shape:
    """面を塗り、with の中の描画をその面で切り抜き、最後に輪郭線を引く。"""

    def __init__(self, pts, col, line=None, w=3, d=None):
        self.d = d or sp(pts)
        self.col, self.line, self.w = col, line, w

    def __enter__(self):
        c = nid('c')
        defs.append(f'<clipPath id="{c}"><path d="{self.d}"/></clipPath>')
        fill(self.d, self.col)
        emit(f'<g clip-path="url(#{c})">')
        return self

    def __exit__(self, *_):
        emit('</g>')
        if self.line:
            emit(f'<path d="{self.d}" fill="none" stroke="{self.line}" stroke-width="{self.w * LINE:.2f}" stroke-linejoin="round"/>')

    def plain(self):
        with self:
            pass


def leaf(x, y, ang, l, w, col, line=None, lw=1.5, bend=0):
    """根元 (x, y) から ang 度へ伸びる葉。"""
    c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))

    def t(u, v):
        v += bend * u * u * l
        return x + c * u * l - s * v, y + s * u * l + c * v
    pts = [t(0, 0) + ('c',), t(.3, w * .42), t(.6, w * .42), t(1, 0) + ('c',), t(.6, -w * .42), t(.3, -w * .42)]
    emit(f'<path d="{sp(pts)}" fill="{col}"' + (f' stroke="{line}" stroke-width="{lw}" stroke-linejoin="round"' if line else '') + '/>')


HAIR = dict(base='#FBDC9B', lite='#FFF4CF', mid='#F0C67F', shade='#DDA765', deep='#C48C52', line='#8E5F38')


class strand:
    """輪郭を閉じない毛束。面は塗るだけで、線は lines に挙げた所だけに引く。"""

    def __init__(self, pts, lines, col, line, w=2.4):
        self.s = shape(pts, col)
        self.lines, self.line, self.w = lines, line, w

    def __enter__(self):
        self.s.__enter__()

    def __exit__(self, *a):
        self.s.__exit__(*a)
        for q in self.lines:
            ink(q, self.line, self.w, .12, .22)


def roll(xl, xr, y0, y1, m=None, C=HAIR, w=2.4, last=False):
    """縦ロールの一巻き。右上の裏から出た帯が、斜めに落ちて左でふくらみ、裏へ潜る。

    xl, xr は左右のふくらみの端、y0 は帯が裏から出る高さ、y1 は潜り終わる高さ。
    m を渡すと x = m を軸に裏返す。last は毛先（くるりと巻いて終わる）。
    """
    X0, X1, Y0, Y1 = (234, 291, 838, 912) if last else (217, 319, 637, 809)

    def t(pts):
        r = [(xl + (q[0] - X0) / (X1 - X0) * (xr - xl), y0 + (q[1] - Y0) / (Y1 - Y0) * (y1 - y0)) + tuple(q[2:]) for q in pts]
        return mir(r, m) if m is not None else r
    if last:
        # 毛先の裏側
        fill(sp(t([(248, 902), (250, 892), (260, 884), (259, 893), (265, 900), (277, 896, 'c'), (274, 908), (257, 912)])), C['shade'])
        out = [(256, 838, 'c'), (268, 848), (284, 849), (291, 864), (285, 878), (266, 885), (253, 893), (249, 902), (254, 910, 'c'), (241, 902), (234, 887), (239, 874), (254, 867), (270, 861), (281, 853, 'c'), (268, 851)]
        a = t([(256, 838), (268, 848), (284, 849), (291, 864), (285, 878), (266, 885), (253, 893), (249, 902)])
        b = t([(281, 853), (270, 861), (254, 867), (239, 874), (234, 887), (241, 902), (257, 912), (272, 909), (277, 896), (265, 900), (258, 893), (260, 887)])
        with strand(t(out), (a, b), C['base'], C['line'], w):
            fill(sp(t([(300, 850), (276, 868), (252, 880), (244, 896), (256, 915), (300, 900)])), C['mid'])
            fill(sp(t([(252, 874, 'c'), (262, 868), (276, 863, 'c'), (268, 872), (256, 878)])), C['lite'])
            ink(t([(286, 858), (262, 872), (244, 882), (243, 898)]), C['line'], 1.4, .5, .5, .55)
        return
    out = [(294, 637, 'c'), (310, 658), (319, 693), (312, 724), (292, 742), (256, 758), (236, 776), (229, 795), (243, 809, 'c'), (226, 795), (217, 768), (225, 737), (254, 713), (284, 694), (302, 674), (306, 662, 'c'), (302, 648)]
    a = t([(294, 637), (310, 658), (319, 693), (312, 724), (292, 742), (256, 758), (236, 776), (229, 795)])
    b = t([(306, 662), (302, 674), (284, 694), (254, 713), (225, 737), (217, 768), (226, 795), (243, 809)])
    with strand(t(out), (a, b), C['base'], C['line'], w):
        # 右の折り返しと、潜っていく左下は暗い
        fill(sp(t([(290, 630), (306, 662), (306, 684), (312, 700), (304, 726), (270, 752), (330, 760), (330, 640)])), C['mid'])
        fill(sp(t([(222, 760), (228, 782), (240, 764), (262, 750), (300, 734), (330, 760), (240, 820), (210, 800)])), C['mid'])
        fill(sp(t([(219, 776), (228, 790), (238, 770), (256, 756), (240, 815), (210, 800)])), C['shade'], .7)
        fill(sp(t([(300, 640), (313, 672), (314, 706), (304, 735), (330, 730), (330, 640)])), C['shade'], .55)
        # 照り。帯の流れに沿った薄い欠片
        fill(sp(t([(238, 742, 'c'), (256, 722), (288, 699, 'c'), (274, 717), (254, 733)])), C['lite'])
        ink(t([(312, 684), (300, 712), (262, 737), (233, 757), (225, 780)]), C['line'], 1.8, .5, .5, .65)


def hollow(xl, xr, y0, y1, nx0, ny0, nxr, m=None, C=HAIR, w=2.4):
    """一巻きの下のくぼみ。次の巻きの出口 (nx0, ny0) までの、帯の裏側を塗る。"""
    fx = lambda x: xl + (x - 217) / 102 * (xr - xl)
    fy = lambda y: y0 + (y - 637) / 172 * (y1 - y0)
    q = [(fx(227), fy(798)), (fx(234), fy(772)), (fx(258), fy(752)), (nx0, ny0 - 3), (nx0 + (nxr - nx0) * .85, ny0 + (y1 - ny0) * .55), (fx(270), fy(805)), (fx(243), fy(811))]
    k = (lambda p: mir(p, m)) if m is not None else (lambda p: p)
    with shape(k(q), C['shade']):
        fill(sp(k([(fx(224), fy(800)), (fx(234), fy(768)), (fx(262), fy(748)), (nx0 + 12, ny0 - 6), (nx0 + 4, ny0 + 9), (fx(256), fy(774)), (fx(243), fy(800))])), C['deep'], .75)
        ink(k([(fx(240), fy(800)), (fx(256), fy(784)), (nx0 + 10, ny0 + 14)]), C['line'], 1.4, .4, .5, .5)


def curl(rolls, tail, m=None, C=HAIR, w=2.4):
    """巻きを上から順に並べる。くぼみを先に、帯をあとに塗る。"""
    al = rolls + [tail]
    for a, b in zip(al, al[1:]):
        r = (256 - 234) / 57 if b is tail else (294 - 217) / 102
        hollow(*a, b[0] + r * (b[1] - b[0]), b[2], b[1], m, C, w)
    roll(*tail, m, C, w, last=True)
    for a in rolls[::-1]:
        roll(*a, m, C, w)


def ruffle(top, bot, n, amp, col='#FFF9F0', shade='#E9DCCF', line='#8D7364', w=2.2, seed=0, folds=.75):
    """フリル。上の線と下の線のあいだに、大小の波を交互に並べる。"""
    M = n * 12
    T, B = resample(sample(top), M), resample(sample(bot), M)
    keep, warp[0], pose[0] = (warp[0], pose[0]), None, None  # ここから先の点は、もう動かし終えている
    ws = [(1.3 if (j + seed) % 2 else .78) * (1 + .28 * math.sin(j * 2.4 + seed * 1.7)) for j in range(n)]
    cs = [0]
    for x in ws:
        cs.append(cs[-1] + x)
    cs = [round(x / cs[-1] * M) for x in cs]
    edge = []
    for j in range(n):
        big = 1 if (j + seed) % 2 else .5
        for i in range(cs[j], cs[j + 1] + (j == n - 1)):
            u = (i - cs[j]) / (cs[j + 1] - cs[j])
            dx, dy = B[i][0] - T[i][0], B[i][1] - T[i][1]
            l = math.hypot(dx, dy) or 1
            a = amp * big * math.sin(u * math.pi) ** .8
            edge.append((B[i][0] + dx / l * a, B[i][1] + dy / l * a))
    with shape(None, col, line, w, d=poly(T + edge[::-1])):
        for j in range(n + 1):
            i = cs[j]
            e = edge[i]
            g = 5 if (j + seed) % 2 else 3
            a, b = edge[max(0, i - g)], edge[min(n * 12, i + (8 - g))]
            q = (e[0] + (T[i][0] - e[0]) * folds, e[1] + (T[i][1] - e[1]) * folds)
            fill(poly([a, e, b, q]), shade)
            ink([e, ((e[0] + q[0]) / 2 + (1.5 if j % 2 else -1.5), (e[1] + q[1]) / 2), q], line, w * .9, 0, .8)
        fill(poly(T + [(t[0] + (e[0] - t[0]) * .16, t[1] + (e[1] - t[1]) * .16) for t, e in zip(T, edge)][::-1]), shade, .8)
    warp[0], pose[0] = keep


def metal(pts, w, closed=False, base='#EDBE66', line='#80501F', hi='#FFEFB8'):
    """金細工の線。暗い縁、地金、細い照りを重ねる。"""
    d = sp(pts, closed)
    for c, k, o in ((line, w + 3, ''), (base, w, ''), (hi, w * .32, ' transform="translate(-.6 -.9)"')):
        emit(f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{f(k)}" stroke-linecap="round" stroke-linejoin="round"{o}/>')


def svg(w=1024, h=1536):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 1024 1536">'
            f'<defs>{"".join(defs)}</defs>\n' + '\n'.join(out) + '\n</svg>\n')
