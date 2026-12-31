"""The cover's doorway (owner, 30 Dec 2026: "make the arch a door opening… open the door to the deen"): an arch with both doors swung open towards
the reader, star-patterned leaves in perspective, warm light in the opening and spilling over the floor. All in mm on the A5 cover."""
from math import cos, sin, pi, sqrt
L, R, TOP, SPR, FLOOR, HOR = 26, 122, 29, 77, 187, 112          # the opening's sides, apex, where the arch begins, the floor, eye level
W = (R - L) / 2; OPEN, NEAR = 19.5, .13                         # how wide an open leaf looks, and how much nearer its free edge is
def door():
    def put(u, y, side):                                        # a point on the closed leaf (u: 0 hinge .. 1 free edge) → on the open one
        k = u * (1 + NEAR) / (1 + NEAR * u); s = 1 + NEAR * k; x = OPEN * k
        return ((L - x) if side < 0 else (R + x), HOR + (y - HOR) * s)
    top = lambda u: SPR - W * sqrt(max(0, 1 - (1 - u) ** 2))
    pts = lambda P: " ".join(f"{x:.2f},{y:.2f}" for x, y in P)
    def leaf(side, a=0.0, m=0.0):                               # the leaf's outline, a in from its edges (a in u, m in mm)
        us = [a + (1 - 2 * a) * i / 40 for i in range(41)]
        return pts([put(u, top(u) + m, side) for u in us] + [put(1 - a, FLOOR - m, side), put(a, FLOOR - m, side)])
    def stars(side):                                            # eight-point stars (two squares) in a grid, joined by short bars
        o, c = [], W / 3
        for i in range(3):
            for j in range(10):
                cx, cy = (i + .5) * c, FLOOR - 7 - (j + .5) * c; r = c * .4
                for t in (0, pi / 4): o.append(f'<polygon points="{pts([put((cx + r * cos(t + k * pi / 2)) / W, cy + r * sin(t + k * pi / 2), side) for k in range(4)])}"/>')
                for dx, dy in ((r, 0), (0, r)):
                    if dx and i == 2: continue
                    o.append(f'<polyline points="{pts([put((cx + dx) / W, cy + dy, side), put((cx + (c - r if dx else 0)) / W, cy + (c - r if dy else 0), side)])}"/>')
        return "".join(o)
    arch = lambda g: f"M{L - g} {FLOOR}V{SPR}A{W + g} {W + g} 0 0 1 {R + g} {SPR}V{FLOOR}"
    side = lambda s, n: (f'<polygon points="{leaf(s)}" fill="url(#lf{n})"/><clipPath id="c{n}"><polygon points="{leaf(s, .07, 4)}"/></clipPath>'
        f'<g clip-path="url(#c{n})" fill="none" stroke="#E3BE66" stroke-width=".38" stroke-linejoin="round" opacity=".75">{stars(s)}</g>'
        f'<polygon points="{leaf(s, .07, 4)}" fill="none" stroke="#E3BE66" stroke-width=".45"/><polygon points="{leaf(s)}" fill="none" stroke="#E9C46A" stroke-width=".6"/>'
        f'<circle cx="{put(.8, 122, s)[0]:.2f}" cy="{put(.8, 122, s)[1]:.2f}" r="1.7" fill="#0F2B29" stroke="#E9C46A" stroke-width=".7"/>')
    grad = lambda n, a, b: f'<linearGradient id="lf{n}" x1="{a}" x2="{b}" y1="0" y2="0"><stop offset="0" stop-color="#2D7466"/><stop offset="1" stop-color="#17443D"/></linearGradient>'
    return (f'<svg class="door" viewBox="0 0 148 210"><defs>{grad(0, 1, 0)}{grad(1, 0, 1)}'
        f'<radialGradient id="lit" gradientUnits="userSpaceOnUse" cx="74" cy="112" r="92"><stop offset="0" stop-color="#FFFBF0"/><stop offset=".55" stop-color="#FFF1CC"/><stop offset="1" stop-color="#F2CE7E"/></radialGradient>'
        f'<radialGradient id="halo" gradientUnits="userSpaceOnUse" cx="74" cy="95" r="118"><stop offset="0" stop-color="#3B8272"/><stop offset=".55" stop-color="#1C4A43"/><stop offset="1" stop-color="#0F2B29"/></radialGradient>'
        f'<linearGradient id="spill" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#FBE3A6"/><stop offset="1" stop-color="#C99F45"/></linearGradient></defs>'
        f'<rect x="-6" y="-4" width="158" height="218" fill="url(#halo)"/><rect x="-6" y="{FLOOR}" width="158" height="27" fill="#0B2220"/>'
        f'<polygon points="{L},{FLOOR} {R},{FLOOR} 141.7,214 6.3,214" fill="url(#spill)"/>'
        f'<path d="{arch(2.6)}" fill="none" stroke="#E9C46A" stroke-width=".5" opacity=".7"/><path d="{arch(0)}Z" fill="url(#lit)"/><path d="{arch(0)}" fill="none" stroke="#E9C46A" stroke-width="1.3"/>'
        f'{side(-1, 0)}{side(1, 1)}</svg>')

def wall():
    """The same wall and floor with no door, for the back of the printed cover."""
    return (f'<svg class="door" viewBox="0 0 148 210"><rect x="-4" y="-4" width="152.1" height="218" fill="url(#halo)"/><rect x="-4" y="{FLOOR}" width="152.1" height="27" fill="#0B2220"/></svg>')
