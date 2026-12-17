#!/usr/bin/env python3
"""Genera un fondo de pantalla isométrico (SVG dentro de HTML) del flujo SDD."""
import math, random, sys

random.seed(7)
W_, H_ = 1920, 1080
C = math.cos(math.radians(30))
OX, OY = 930, 640
FH = 88          # altura de planta
SLAB = 9

def P(x, y, z):
    return (OX + (x - y) * C, OY + (x + y) * 0.5 - z)

def pts(*ps):
    return " ".join(f"{a:.1f},{b:.1f}" for a, b in (P(*p) for p in ps))

def poly(points, fill, stroke="#1d2433", sw=1.4, extra=""):
    return f'<polygon points="{points}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round" {extra}/>'

def shade(hexc, f):
    h = hexc.lstrip("#")
    r, g, b = (int(h[i:i+2], 16) for i in (0, 2, 4))
    if f < 1:
        r, g, b = (int(c * f) for c in (r, g, b))
    else:
        r, g, b = (int(c + (255 - c) * (f - 1)) for c in (r, g, b))
    return f"#{r:02x}{g:02x}{b:02x}"

def box(x0, y0, z0, w, d, h, top, left, right, sw=1.4):
    z1 = z0 + h
    s = []
    s.append(poly(pts((x0+w, y0, z0), (x0+w, y0+d, z0), (x0+w, y0+d, z1), (x0+w, y0, z1)), right, sw=sw))
    s.append(poly(pts((x0, y0+d, z0), (x0+w, y0+d, z0), (x0+w, y0+d, z1), (x0, y0+d, z1)), left, sw=sw))
    s.append(poly(pts((x0, y0, z1), (x0+w, y0, z1), (x0+w, y0+d, z1), (x0, y0+d, z1)), top, sw=sw))
    return "\n".join(s)

def mat_left(x, y, z):
    sx, sy = P(x, y, z)
    return f"matrix({C:.4f},0.5,0,1,{sx:.1f},{sy:.1f})"

def mat_right(x, y, z):
    sx, sy = P(x, y, z)
    return f"matrix({C:.4f},-0.5,0,1,{sx:.1f},{sy:.1f})"

INK = "#1d2433"
STEPS = [
    dict(n=1, title="Contexto y constitución", tag="CIMIENTOS", color="#E2553A",
         items=["Reglas globales y stack técnico", "Restricciones de seguridad", "Deltas del codebase actual"], gate=None),
    dict(n=2, title="Especificar y clarificar", tag="QUÉ Y POR QUÉ", color="#F28B24",
         items=["Comportamiento y edge cases", "Criterios de aceptación", "Preguntas abiertas resueltas"], gate="Gate humano 1 · Aprobar spec"),
    dict(n=3, title="Planificación técnica", tag="CÓMO", color="#E9B62C",
         items=["Arquitectura, módulos y datos", "Detección de inconsistencias", "Decisiones documentadas"], gate="Gate humano 2 · Validar diseño"),
    dict(n=4, title="Desglose de tareas", tag="ORDEN", color="#4FA866",
         items=["Tareas atómicas y dependencias", "Trazabilidad con requisitos", "Orden de ejecución"], gate="Gate humano 3 · Confirmar plan"),
    dict(n=5, title="Implementación", tag="CONSTRUIR", color="#219E9A",
         items=["Ejecución tarea a tarea", "Control de contexto", "Tests unitarios y de integración"], gate=None),
    dict(n=6, title="Verificación y sincronización", tag="CERRAR", color="#3C6FB4",
         items=["Validación de escenarios", "Actualizar la spec sin drift", "Sincronización final y cierre"], gate=None),
]
# (dx, dy, w, d) por planta: voladizos alternos
FOOT = [(0, 0, 232, 232), (-16, 10, 244, 226), (14, -14, 228, 246),
        (-8, 18, 244, 222), (18, 2, 224, 236), (2, -12, 236, 246)]

out = []
anchors = {}

# ---------------- fondo ----------------
defs = f'''
<defs>
  <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#7FC6E4"/><stop offset="0.55" stop-color="#BFE4EE"/><stop offset="1" stop-color="#F7E6C8"/>
  </linearGradient>
  <linearGradient id="sand" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#EBCFA2"/><stop offset="1" stop-color="#E0B98A"/>
  </linearGradient>
  <linearGradient id="glass" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#2E4E6E"/><stop offset="1" stop-color="#1C2C44"/>
  </linearGradient>
  <radialGradient id="glow" cx="0.5" cy="0.5" r="0.5">
    <stop offset="0" stop-color="#FFF3B0" stop-opacity="0.95"/><stop offset="1" stop-color="#FFF3B0" stop-opacity="0"/>
  </radialGradient>
  <pattern id="grain" width="6" height="6" patternUnits="userSpaceOnUse">
    <circle cx="1" cy="1" r="0.6" fill="#ffffff" opacity="0.10"/><circle cx="4" cy="4" r="0.5" fill="#000" opacity="0.05"/>
  </pattern>
  <filter id="shadow" x="-10%" y="-10%" width="130%" height="140%">
    <feDropShadow dx="0" dy="6" stdDeviation="8" flood-color="#1d2433" flood-opacity="0.22"/>
  </filter>
</defs>'''
out.append(defs)
out.append(f'<rect width="{W_}" height="{H_}" fill="url(#sky)"/>')
# sol
out.append('<circle cx="1530" cy="170" r="70" fill="#FFE9A8" opacity="0.9"/><circle cx="1530" cy="170" r="140" fill="url(#glow)" opacity="0.6"/>')
# nubes
def cloud(x, y, s):
    return (f'<g transform="translate({x},{y}) scale({s})" fill="#ffffff" opacity="0.92">'
            '<rect x="-60" y="0" width="200" height="34" rx="17"/><circle cx="0" cy="4" r="30"/>'
            '<circle cx="45" cy="-10" r="40"/><circle cx="95" cy="6" r="28"/></g>')
for c in [(640, 150, 0.9), (1240, 100, 0.7), (1760, 300, 1.0), (330, 330, 0.6), (1180, 330, 0.55)]:
    out.append(cloud(*c))
# pájaros
for bx, by in [(1330, 250), (1352, 238), (1372, 256), (520, 420), (540, 410)]:
    out.append(f'<path d="M{bx-7},{by} q7,-6 7,0 q0,-6 7,0" fill="none" stroke="{INK}" stroke-width="1.4"/>')
# mesetas lejanas
HZ = 720
out.append(f'<path d="M0,{HZ} L0,{HZ-40} L90,{HZ-46} L120,{HZ-78} L260,{HZ-82} L290,{HZ-50} L420,{HZ-44} L470,{HZ} Z" fill="#D9A27A" opacity="0.75"/>')
out.append(f'<path d="M1380,{HZ} L1420,{HZ-58} L1600,{HZ-62} L1640,{HZ-30} L1760,{HZ-34} L1790,{HZ-90} L1920,{HZ-94} L1920,{HZ} Z" fill="#D9A27A" opacity="0.75"/>')
out.append(f'<path d="M0,{HZ} L1920,{HZ} L1920,{H_} L0,{H_} Z" fill="url(#sand)"/>')
# rejilla isométrica en el suelo
g = []
for k in range(-30, 31):
    x1, y1 = OX + k * 80, HZ
    g.append(f'<line x1="{x1}" y1="{HZ}" x2="{x1 - 700*C*2}" y2="{HZ + 700}" />')
    g.append(f'<line x1="{x1}" y1="{HZ}" x2="{x1 + 700*C*2}" y2="{HZ + 700}" />')
out.append(f'<g stroke="#ffffff" stroke-opacity="0.22" stroke-width="1">{"".join(g)}</g>')

# postes eléctricos a la izquierda (guiño a la referencia)
def pole(x, y, h):
    return (f'<g stroke="{INK}" stroke-width="2.2" fill="none">'
            f'<line x1="{x}" y1="{y}" x2="{x}" y2="{y-h}" stroke="#7a4f2e" stroke-width="5"/>'
            f'<line x1="{x-22}" y1="{y-h+12}" x2="{x+22}" y2="{y-h+12}" stroke="#7a4f2e" stroke-width="4"/></g>')
out.append(pole(560, 905, 210))
out.append(pole(700, 790, 120))
out.append(f'<path d="M538,707 Q620,760 682,682" fill="none" stroke="{INK}" stroke-width="1.3"/>'
           f'<path d="M582,707 Q650,750 718,682" fill="none" stroke="{INK}" stroke-width="1.3"/>')

# ---------------- plinto / plaza ----------------
out.append(f'<g filter="url(#shadow)">{box(-70, -70, -20, 372, 372, 20, "#F3E6CF", "#C9A981", "#B4936B")}</g>')
# baldosas en la plaza
tiles = []
for k in range(1, 9):
    t = -70 + k * 372 / 9
    tiles.append(f'<polyline points="{pts((t, -70, 0), (t, 302, 0))}" />')
    tiles.append(f'<polyline points="{pts((-70, t, 0), (302, t, 0))}" />')
out.append(f'<g fill="none" stroke="#d9c4a2" stroke-width="1">{"".join(tiles)}</g>')

# ---------------- plantas ----------------
def lit_panels(x0, y0, w, d, z0, h, n):
    """Paneles iluminados + siluetas en la fachada acristalada derecha."""
    s = []
    X = x0 + w
    cols = int(d // 26)
    for c in range(cols):
        u0 = 6 + c * 26
        if random.random() < 0.45:
            col = random.choice(["#FFE3A1", "#FFD27A", "#CFEAF6"])
            yA, yB = y0 + d - u0, y0 + d - u0 - 22
            zt, zb = z0 + h - 18, z0 + 6
            s.append(poly(pts((X, yA, zb), (X, yB, zb), (X, yB, zt), (X, yA, zt)), col, stroke="none", sw=0, extra='opacity="0.92"'))
            if False:  # persona
                um = (yA + yB) / 2
                hx, hy = P(X, um, zb + 32)
                s.append(f'<circle cx="{hx:.1f}" cy="{hy:.1f}" r="4.2" fill="{INK}"/>')
                bx, by = P(X, um + 4, zb + 26)
                s.append(f'<path d="M{bx:.1f},{by:.1f} l6.9,-4 l0,26 l-6.9,4 z" fill="{INK}"/>')
    # montantes
    for c in range(cols + 1):
        u = 3 + c * 26
        s.append(f'<polyline points="{pts((X, y0+d-u, z0+4), (X, y0+d-u, z0+h-14))}" stroke="#9fb6cc" stroke-width="1" fill="none" opacity="0.7"/>')
    # reflejo diagonal
    s.append(poly(pts((X, y0+d-20, z0+4), (X, y0+d-50, z0+4), (X, y0+d-110, z0+h-14), (X, y0+d-80, z0+h-14)),
                  "#ffffff", stroke="none", sw=0, extra='opacity="0.10"'))
    return "\n".join(s)

for i, st in enumerate(STEPS):
    dx, dy, w, d = FOOT[i]
    z0 = i * FH
    col = st["color"]
    # losa
    out.append(box(dx - 7, dy - 7, z0, w + 14, d + 14, SLAB, "#FBF5EA", "#E6DCCB", "#D3C7B3"))
    zb = z0 + SLAB
    h = FH - SLAB
    # cuerpo
    out.append(box(dx, dy, zb, w, d, h, shade(col, 0.8), col, "url(#glass)"))
    # banda superior (antepecho) en fachada derecha
    X = dx + w
    out.append(poly(pts((X, dy, zb+h-14), (X, dy+d, zb+h-14), (X, dy+d, zb+h), (X, dy, zb+h)), shade(col, 0.78)))
    out.append(lit_panels(dx, dy, w, d, zb, h, i))
    # fachada izquierda: número grande + ventana corrida
    Y = dy + d
    out.append(f'<g transform="{mat_left(dx + 14, Y, zb + h - 8)}">'
               f'<text x="0" y="70" font-family="Space Grotesk" font-weight="700" font-size="54" fill="#ffffff">{st["n"]:02d}</text>'
                              f'</g>')
    # ventana corrida en fachada izquierda
    wx0, wx1 = dx + 132, dx + w - 12
    out.append(poly(pts((wx0, Y, zb + 14), (wx1, Y, zb + 14), (wx1, Y, zb + h - 18), (wx0, Y, zb + h - 18)), "url(#glass)", sw=1.2))
    for k in range(int((wx1 - wx0) // 24)):
        xx = wx0 + 6 + k * 24
        if random.random() < 0.5:
            out.append(poly(pts((xx, Y, zb+18), (xx+18, Y, zb+18), (xx+18, Y, zb+h-22), (xx, Y, zb+h-22)),
                            random.choice(["#FFE3A1", "#FFD27A"]), stroke="none", sw=0, extra='opacity="0.85"'))
    for k in range(int((wx1 - wx0) // 24) + 1):
        xx = wx0 + 3 + k * 24
        out.append(f'<polyline points="{pts((xx, Y, zb+14), (xx, Y, zb+h-18))}" stroke="#9fb6cc" stroke-width="1" fill="none" opacity="0.7"/>')
    # marca de gate humano en la fachada
    if st["gate"]:
        gx, gy = P(dx + 108, Y, zb + 24)
        out.append(f'<g transform="translate({gx:.1f},{gy:.1f})"><circle r="12" fill="#D7263D" stroke="#fff" stroke-width="2"/>'
                   f'<text y="5" text-anchor="middle" font-size="14" fill="#fff" font-family="Inter" font-weight="800">★</text></g>')
    # anclajes para las flechas
    anchors[st["n"]] = dict(
        L=P(dx + 4, Y + 7, z0 + SLAB * 0.5),
        R=P(X, dy + d * 0.45, zb + h * 0.5))

# ---------------- azotea ----------------
dx, dy, w, d = FOOT[-1]
zt = 6 * FH
out.append(box(dx - 4, dy - 4, zt, w + 8, d + 8, 8, "#F4EEE3", "#DCD2C0", "#C8BCA7"))
zt += 8
# paneles solares
for r in range(3):
    for c in range(2):
        px, py = dx + 20 + c * 62, dy + 24 + r * 46
        out.append(poly(pts((px, py, zt+10), (px+52, py, zt+10), (px+52, py+34, zt+2), (px, py+34, zt+2)), "#2F5FA8", sw=1.2))
        out.append(f'<polyline points="{pts((px+26, py, zt+10), (px+26, py+34, zt+2))}" stroke="#9cc0f0" stroke-width="0.8" fill="none"/>')
# baliza SPEC (fuente única de verdad)
bx, by = dx + 150, dy + 120
out.append(box(bx, by, zt, 16, 16, 120, "#cfd6df", "#9aa6b5", "#7f8b9b"))
gxy = P(bx + 8, by + 8, zt + 150)
out.append(f'<circle cx="{gxy[0]:.1f}" cy="{gxy[1]:.1f}" r="95" fill="url(#glow)"/>')
out.append(box(bx - 50, by + 14, zt + 70, 118, 8, 62, "#FFD34E", "#FFE27A", "#E7B629", sw=1.6))
out.append(f'<g transform="{mat_left(bx - 42, by + 22, zt + 126)}">'
           f'<text x="0" y="30" font-family="Space Grotesk" font-weight="700" font-size="32" fill="{INK}">SPEC</text>'
           f'<text x="1" y="48" font-family="JetBrains Mono" font-weight="700" font-size="9.5" letter-spacing="1" fill="{INK}">SINGLE SOURCE</text></g>')
out.append(box(bx + 4, by + 4, zt + 120, 8, 8, 18, "#fff", "#eee", "#ddd"))
lx, ly = P(bx + 8, by + 8, zt + 146)
out.append(f'<circle cx="{lx:.1f}" cy="{ly:.1f}" r="9" fill="#FFF7C2" stroke="{INK}" stroke-width="1.4"/>')
# antena
ax, ay = P(dx + 40, dy + 200, zt)
out.append(f'<line x1="{ax:.1f}" y1="{ay:.1f}" x2="{ax:.1f}" y2="{ay-90:.1f}" stroke="{INK}" stroke-width="2"/>'
           f'<circle cx="{ax:.1f}" cy="{ay-92:.1f}" r="4" fill="#D7263D"/>'
           f'<line x1="{ax-12:.1f}" y1="{ay-60:.1f}" x2="{ax+12:.1f}" y2="{ay-66:.1f}" stroke="{INK}" stroke-width="1.6"/>')
# banderines
f0 = P(dx + 6, dy + 236, zt + 40); f1 = P(dx + 226, dy + 236, zt + 40)
out.append(f'<line x1="{f0[0]:.1f}" y1="{f0[1]:.1f}" x2="{f0[0]:.1f}" y2="{f0[1]+40:.1f}" stroke="{INK}" stroke-width="1.6"/>'
           f'<line x1="{f1[0]:.1f}" y1="{f1[1]:.1f}" x2="{f1[0]:.1f}" y2="{f1[1]+40:.1f}" stroke="{INK}" stroke-width="1.6"/>'
           f'<path d="M{f0[0]:.1f},{f0[1]:.1f} Q{(f0[0]+f1[0])/2:.1f},{(f0[1]+f1[1])/2+14:.1f} {f1[0]:.1f},{f1[1]:.1f}" fill="none" stroke="{INK}" stroke-width="1"/>')
for k in range(1, 12):
    t = k / 12
    xq = (1-t)**2*f0[0] + 2*(1-t)*t*(f0[0]+f1[0])/2 + t*t*f1[0]
    yq = (1-t)**2*f0[1] + 2*(1-t)*t*((f0[1]+f1[1])/2+14) + t*t*f1[1]
    out.append(f'<path d="M{xq-4:.1f},{yq:.1f} L{xq+4:.1f},{yq:.1f} L{xq:.1f},{yq+9:.1f} Z" fill="{STEPS[k%6]["color"]}"/>')

# ---------------- escalera exterior (flujo ascendente) ----------------
# columna de flechas en la arista frontal: indica que se sube planta a planta
for i in range(5):
    dx_, dy_, w_, d_ = FOOT[i]
    cx, cy = P(dx_ + w_ + 34, dy_ + d_ + 34, i * FH + FH * 0.85)
    out.append(f'<g transform="translate({cx:.1f},{cy:.1f})"><circle r="11" fill="#ffffff" stroke="{INK}" stroke-width="1.6"/>'
               f'<path d="M-5,3 L0,-4 L5,3" fill="none" stroke="{INK}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></g>')

# ---------------- vegetación y personas ----------------
def tree(x, y, z, s=1.0, col="#5E9E57"):
    bx, by = P(x, y, z)
    return (f'<g transform="translate({bx:.1f},{by:.1f}) scale({s})">'
            f'<ellipse cx="0" cy="2" rx="16" ry="6" fill="#000" opacity="0.12"/>'
            f'<rect x="-2.5" y="-22" width="5" height="24" fill="#7a4f2e"/>'
            f'<circle cx="0" cy="-36" r="20" fill="{col}" stroke="{INK}" stroke-width="1.4"/>'
            f'<circle cx="-6" cy="-42" r="7" fill="#ffffff" opacity="0.25"/></g>')
def cactus(sx, sy, s=1.0):
    return (f'<g transform="translate({sx},{sy}) scale({s})" fill="#4C8C4A" stroke="{INK}" stroke-width="1.5">'
            f'<rect x="-7" y="-60" width="14" height="60" rx="7"/><path d="M-7,-30 h-10 a5,5 0 0 1 -5,-5 v-14 a5,5 0 0 1 10,0 v9 h5"/>'
            f'<path d="M7,-38 h9 a5,5 0 0 0 5,-5 v-10 a5,5 0 0 0 -10,0 v6 h-4"/></g>')
def person(x, y, z, col):
    bx, by = P(x, y, z)
    return (f'<g transform="translate({bx:.1f},{by:.1f})"><ellipse cy="1" rx="6" ry="2.5" fill="#000" opacity="0.15"/>'
            f'<rect x="-4" y="-18" width="8" height="18" rx="4" fill="{col}" stroke="{INK}" stroke-width="1"/>'
            f'<circle cy="-23" r="4.5" fill="#F1C7A3" stroke="{INK}" stroke-width="1"/></g>')
out.append(tree(-50, 250, 0, 1.0))
out.append(tree(250, -50, 0, 0.9, "#6FB06A"))
out.append(tree(285, 40, 0, 1.05))
out.append(person(40, 285, 0, "#E2553A"))
out.append(person(70, 280, 0, "#3C6FB4"))
out.append(person(270, 150, 0, "#F28B24"))
out.append(person(272, 120, 0, "#219E9A"))
out.append(cactus(1290, 980, 1.2))
out.append(cactus(470, 1010, 0.9))
out.append(cactus(1840, 900, 0.8))
for sx, sy in [(380, 960), (1420, 1030), (1650, 980), (230, 880), (820, 1050)]:
    out.append(f'<ellipse cx="{sx}" cy="{sy}" rx="22" ry="8" fill="#9DB46A" stroke="{INK}" stroke-width="1"/>')

# ---------------- carteles + flechas ----------------
CW = 372
def card(n, x, y, side):
    st = STEPS[n - 1]
    col = st["color"]
    items = st["items"]
    hgt = 92 + 26 * (len(items) - 1) + (52 if st["gate"] else 22)
    s = [f'<g filter="url(#shadow)">']
    s.append(f'<rect x="{x}" y="{y}" width="{CW}" height="{hgt}" rx="14" fill="#FFFDF8" stroke="{INK}" stroke-width="2"/>')
    s.append(f'<rect x="{x}" y="{y}" width="{CW}" height="8" rx="4" fill="{col}"/>')
    s.append('</g>')
    # badge
    s.append(f'<g transform="translate({x+30},{y+42})"><circle r="19" fill="{col}" stroke="{INK}" stroke-width="2"/>'
             f'<text y="7" text-anchor="middle" font-family="Space Grotesk" font-weight="700" font-size="20" fill="#fff">{n}</text></g>')
    s.append(f'<text x="{x+60}" y="{y+37}" font-family="JetBrains Mono" font-weight="700" font-size="10.5" letter-spacing="1.8" fill="{shade(col,0.7)}">PASO {n} · {st["tag"]}</text>')
    s.append(f'<text x="{x+60}" y="{y+58}" font-family="Space Grotesk" font-weight="700" font-size="21" fill="{INK}">{st["title"]}</text>')
    yy = y + 92
    for it in items:
        s.append(f'<rect x="{x+60}" y="{yy-8}" width="7" height="7" rx="1.5" fill="{col}"/>')
        s.append(f'<text x="{x+76}" y="{yy}" font-family="Inter" font-weight="500" font-size="15" fill="#2d3546">{it}</text>')
        yy += 26
    if st["gate"]:
        s.append(f'<rect x="{x+56}" y="{yy-12}" width="{CW-80}" height="28" rx="14" fill="#D7263D"/>')
        s.append(f'<text x="{x+72}" y="{yy+7}" font-family="Inter" font-weight="800" font-size="12.5" letter-spacing="0.2" fill="#fff">★  {st["gate"].upper()}</text>')
    # flecha
    ax, ay = anchors[n][side]
    if side == "L":
        sx_, sy_ = x + CW, y + 42
        mid = ax - 46
    else:
        sx_, sy_ = x, y + 42
        mid = ax + 70
    path = f'M{sx_},{sy_} H{mid:.1f} L{ax:.1f},{ay:.1f}'
    s.insert(0, f'<path d="{path}" fill="none" stroke="#ffffff" stroke-width="7" stroke-linecap="round" stroke-linejoin="round" opacity="0.85"/>'
                f'<path d="{path}" fill="none" stroke="{INK}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>'
                f'<circle cx="{ax:.1f}" cy="{ay:.1f}" r="8" fill="{col}" stroke="{INK}" stroke-width="2.2"/>'
                f'<circle cx="{ax:.1f}" cy="{ay:.1f}" r="2.6" fill="{INK}"/>')
    return "\n".join(s), hgt

LX, RX = 92, 1456
layout = {1: (LX, 760, "L"), 3: (LX, 560, "L"), 5: (LX, 380, "L"),
          2: (RX, 690, "R"), 4: (RX, 485, "R"), 6: (RX, 300, "R")}
for n, (x, y, side) in layout.items():
    out.append(card(n, x, y, side)[0])

# ---------------- título ----------------
out.append(f'''
<g>
  <text x="92" y="92" font-family="JetBrains Mono" font-weight="700" font-size="13" letter-spacing="3" fill="{INK}">MAPA DE FLUJO · SDD · 6 PLANTAS</text>
  <text x="88" y="152" font-family="Space Grotesk" font-weight="700" font-size="58" letter-spacing="-1.5" fill="{INK}">Spec-Driven</text>
  <text x="88" y="208" font-family="Space Grotesk" font-weight="700" font-size="58" letter-spacing="-1.5" fill="{INK}">Development<tspan fill="#E2553A">.</tspan></text>
  <rect x="92" y="230" width="410" height="34" rx="17" fill="{INK}"/>
  <text x="112" y="253" font-family="Inter" font-weight="600" font-size="15" fill="#FFE27A">La spec es la fuente única de verdad</text>
  <text x="92" y="300" font-family="Inter" font-weight="600" font-size="15" fill="{INK}" opacity="0.8">↑  Se lee de abajo arriba: una planta = un paso</text>
</g>''')

# ---------------- leyenda inferior ----------------
legend_y = 1042
out.append(f'<rect x="1456" y="{legend_y-26}" width="{CW}" height="40" rx="20" fill="{INK}" opacity="0.92"/>')
out.append(f'<g transform="translate(1478,{legend_y-6})"><circle r="10" fill="#D7263D" stroke="#fff" stroke-width="1.6"/>'
           f'<text y="4.5" text-anchor="middle" font-size="12" fill="#fff" font-family="Inter" font-weight="800">★</text></g>'
           f'<text x="1496" y="{legend_y-1}" font-family="Inter" font-weight="600" font-size="13.5" fill="#fff">Gate humano</text>'
           f'<g transform="translate(1612,{legend_y-6})"><circle r="10" fill="#fff"/><path d="M-4.5,2.5 L0,-3.5 L4.5,2.5" fill="none" stroke="{INK}" stroke-width="2" stroke-linecap="round"/></g>'
           f'<text x="1630" y="{legend_y-1}" font-family="Inter" font-weight="600" font-size="13.5" fill="#fff">Avanza al siguiente paso</text>')
out.append(f'<text x="92" y="{legend_y-1}" font-family="JetBrains Mono" font-weight="700" font-size="11.5" letter-spacing="1.5" fill="{INK}" opacity="0.65">↺ AL CERRAR, LA SPEC ACTUALIZADA ALIMENTA EL SIGUIENTE CICLO</text>')

# grano global
out.append(f'<rect width="{W_}" height="{H_}" fill="url(#grain)"/>')

svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W_} {H_}" width="{W_}" height="{H_}">' + "\n".join(out) + "</svg>"
html = f'''<!DOCTYPE html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;700&family=Inter:wght@500;600;800&family=JetBrains+Mono:wght@700&display=block" rel="stylesheet">
<style>html,body{{margin:0;padding:0;background:#000}} svg{{display:block}}</style></head><body>{svg}</body></html>'''
open(sys.argv[1], "w").write(html)
