#!/usr/bin/env python3
"""
Generates the animated ASCII SVGs used in the profile README.

    python3 assets/generate.py

GitHub strips JS/CSS from READMEs, but animated SVGs served as <img> still
run their SMIL + CSS animations. Every line of text gets an explicit
textLength, so the ASCII art stays aligned whatever monospace font the
viewer's machine falls back to.
"""
from html import escape
from pathlib import Path
import math
import random

OUT = Path(__file__).resolve().parent
FONT = "'JetBrains Mono','Fira Code','Cascadia Code',Consolas,'DejaVu Sans Mono',Menlo,monospace"

# palette (matches the pastel capsule header)
AMBER, BLUE, GREEN = "#FFE082", "#81D4FA", "#A5D6A7"
ORANGE, TEAL, PINK = "#F59E0B", "#2E9C89", "#F48FB1"
FG, DIM, BG, BG2 = "#E6EDF3", "#6E7681", "#0D1117", "#161B22"


# ───────────────────────── helpers ─────────────────────────
def txt(x, y, s, cw, fill=FG, size=None, extra=""):
    """One run of monospace text, forced to exactly len(s)*cw wide."""
    lead = len(s) - len(s.lstrip(" "))
    s = s.strip(" ")
    if not s:
        return ""
    x = x + lead * cw
    fs = f' font-size="{size}"' if size else ""
    return (f'<text x="{x:.1f}" y="{y:.1f}" fill="{fill}"{fs} textLength="{len(s) * cw:.1f}" '
            f'lengthAdjust="spacingAndGlyphs"{extra}>{escape(s)}</text>')


def segs(x, y, parts, cw, size=None):
    """A line made of differently coloured segments: [(text, colour), ...]."""
    out, col = [], 0
    for s, c in parts:
        out.append(txt(x + col * cw, y, s, cw, c, size))
        col += len(s)
    return "".join(out)


def block(x, y, lines, cw, lh, fill=FG, size=None):
    return "".join(txt(x, y + i * lh, l, cw, fill, size) for i, l in enumerate(lines))


def kt(times, T):
    """keyTimes string, strictly increasing, starting at 0."""
    ks, last = [], -1.0
    for t in times:
        k = max(0.0, min(1.0, t / T))
        if k <= last:
            k = last + 0.0001
        ks.append(k)
        last = k
    return ";".join(f"{k:.4f}" for k in ks)


def vis(on, off, T):
    """Discrete opacity animation: visible from `on` to `off` (seconds) in a loop of T."""
    times, vals = [0], ["0"]
    if on <= 0:
        vals = ["1"]
    else:
        times.append(on); vals.append("1")
    if off is not None and off < T:
        times.append(off); vals.append("0")
    return (f'<animate attributeName="opacity" values="{";".join(vals)}" keyTimes="{kt(times, T)}" '
            f'dur="{T}s" calcMode="discrete" repeatCount="indefinite"/>')


def g(on, off, T, inner):
    return f'<g opacity="0">{vis(on, off, T)}{inner}</g>'


def svg(w, h, body, style=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'font-family="{FONT}" xml:space="preserve">'
            f'<style>{style}</style>{body}</svg>\n')


def write(name, content):
    (OUT / name).write_text(content, encoding="utf-8")
    print(f"wrote assets/{name}  ({len(content) / 1024:.1f} KiB)")


# ───────────────────────── hero ─────────────────────────
def hero():
    W, H = 900, 260
    banner = [
        " █████╗ ██╗  ██╗███╗   ███╗ █████╗ ██╗     ",
        "██╔══██╗██║ ██╔╝████╗ ████║██╔══██╗██║     ",
        "███████║█████╔╝ ██╔████╔██║███████║██║     ",
        "██╔══██║██╔═██╗ ██║╚██╔╝██║██╔══██║██║     ",
        "██║  ██║██║  ██╗██║ ╚═╝ ██║██║  ██║███████╗",
        "╚═╝  ╚═╝╚═╝  ╚═╝╚═╝     ╚═╝╚═╝  ╚═╝╚══════╝",
    ]
    size, cw, lh = 24, 14.4, 25
    bw = len(banner[0]) * cw
    bx, by = (W - bw) / 2, 66

    def ban(fill, cls=""):
        c = f' class="{cls}"' if cls else ""
        return f'<g{c}>' + block(bx, by, banner, cw, lh, fill, size) + '</g>'

    rnd = random.Random(7)
    stars = "".join(
        f'<circle cx="{rnd.uniform(10, W - 10):.0f}" cy="{rnd.uniform(10, H - 10):.0f}" '
        f'r="{rnd.choice([0.7, 1, 1.3])}" fill="#fff" class="tw" '
        f'style="animation-delay:{rnd.uniform(0, 4):.2f}s;animation-duration:{rnd.uniform(2.5, 5):.2f}s"/>'
        for _ in range(55))

    sub = "cs student  ·  ui tinkerer  ·  firmware flasher  ·  fpv pilot"
    scw = 9.0
    sx = (W - len(sub) * scw) / 2
    T = 9.0
    type_end = 3.0
    steps = len(sub)
    widths = ";".join(f"{i * scw:.1f}" for i in range(steps + 1))
    times = [0] + [0.4 + (type_end - 0.4) * i / steps for i in range(1, steps + 1)]

    style = f"""
    text{{white-space:pre}}
    .tw{{animation:tw 3s ease-in-out infinite;opacity:.15}}
    @keyframes tw{{50%{{opacity:.9}}}}
    .ga{{animation:ga 4.2s steps(1) infinite;opacity:0}}
    .gb{{animation:gb 4.2s steps(1) infinite;opacity:0}}
    @keyframes ga{{0%,86%,100%{{opacity:0;transform:translate(0,0)}}87%{{opacity:.85;transform:translate(-5px,1px)}}89%{{opacity:.85;transform:translate(4px,-2px)}}91%{{opacity:.6;transform:translate(-2px,0)}}93%{{opacity:0}}}}
    @keyframes gb{{0%,86%,100%{{opacity:0;transform:translate(0,0)}}87%{{opacity:.85;transform:translate(5px,-1px)}}89%{{opacity:.85;transform:translate(-4px,2px)}}91%{{opacity:.6;transform:translate(3px,0)}}93%{{opacity:0}}}}
    .main{{animation:jit 4.2s steps(1) infinite}}
    @keyframes jit{{0%,86%,94%,100%{{transform:translate(0,0)}}88%{{transform:translate(2px,0) skewX(-6deg)}}90%{{transform:translate(-2px,0)}}}}
    .scan{{animation:scan 5s linear infinite}}
    @keyframes scan{{from{{transform:translateY(-20px)}}to{{transform:translateY({H + 20}px)}}}}
    .dot{{animation:blink 1.2s steps(1) infinite}}
    @keyframes blink{{50%{{opacity:0}}}}
    """

    body = f"""
    <defs>
      <linearGradient id="grad" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="{W}" y2="0" spreadMethod="repeat">
        <stop offset="0" stop-color="{AMBER}"/><stop offset=".33" stop-color="{BLUE}"/>
        <stop offset=".66" stop-color="{GREEN}"/><stop offset="1" stop-color="{AMBER}"/>
        <animateTransform attributeName="gradientTransform" type="translate" from="0 0" to="{W} 0" dur="6s" repeatCount="indefinite"/>
      </linearGradient>
      <pattern id="crt" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="2" fill="#000" opacity=".28"/></pattern>
      <radialGradient id="vig" cx="50%" cy="50%" r="75%"><stop offset=".55" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".75"/></radialGradient>
      <clipPath id="frame"><rect width="{W}" height="{H}" rx="14"/></clipPath>
      <clipPath id="typ"><rect x="{sx}" y="{H - 62}" height="30" width="0">
        <animate attributeName="width" values="{widths};{widths.split(';')[-1]}" keyTimes="{kt(times + [T], T)}" dur="{T}s" calcMode="discrete" repeatCount="indefinite"/>
      </rect></clipPath>
    </defs>
    <g clip-path="url(#frame)">
      <rect width="{W}" height="{H}" fill="{BG}"/>
      {stars}
      {ban("#FF2BD6", "ga")}
      {ban("#00E5FF", "gb")}
      {ban("url(#grad)", "main")}
      <g clip-path="url(#typ)">{txt(sx, H - 40, sub, scw, FG, 15)}</g>
      <rect x="{sx + len(sub) * scw + 4}" y="{H - 54}" width="8" height="17" fill="{ORANGE}" class="dot"/>
      <circle cx="28" cy="26" r="4.5" fill="#3FB950" class="dot"/>
      {txt(40, 31, "SYSTEM ONLINE", 7.8, "#3FB950", 13)}
      {txt(W - 28 - 15 * 7.8, 31, "v2026.12 // MY", 7.8, DIM, 13)}
      <rect width="{W}" height="{H}" fill="url(#crt)"/>
      <rect class="scan" y="0" width="{W}" height="18" fill="#fff" opacity=".05"/>
      <rect width="{W}" height="{H}" fill="url(#vig)"/>
    </g>
    <rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="14" fill="none" stroke="#30363D"/>
    """
    write("hero.svg", svg(W, H, body, style))


# ───────────────────────── terminal ─────────────────────────
def terminal():
    W = 860
    size, cw, lh = 14, 8.4, 21
    X0, Y0 = 24, 70
    CPS = 0.07  # seconds per typed char
    prompt = [("akmal", GREEN), ("@", FG), ("uitm", BLUE), (":", FG), ("~", ORANGE), ("$ ", FG)]
    plen = sum(len(s) for s, _ in prompt)

    els, cursor = [], [(0, X0 + plen * cw, Y0)]
    state = {"t": 0.6, "row": 0}
    events = []  # (on, element-without-anim) collected, wrapped later when T is known

    def y(row):
        return Y0 + row * lh

    def command(cmd, pause_after=0.35):
        row, t = state["row"], state["t"]
        events.append((t, segs(X0, y(row), prompt, cw, size)))
        cursor.append((t, X0 + plen * cw, y(row)))
        cx = X0 + plen * cw
        t0 = t + 0.45
        for i in range(1, len(cmd) + 1):
            events.append((t0 + i * CPS, txt(cx + (i - 1) * cw, y(row), cmd[i - 1], cw, FG, size)))
            cursor.append((t0 + i * CPS, cx + i * cw, y(row)))
        state["t"] = t0 + len(cmd) * CPS + pause_after
        state["row"] += 1
        cursor.append((state["t"], -50, y(row)))  # hide while output prints

    def output(parts_list, gap=0.09):
        for parts in parts_list:
            if parts:
                events.append((state["t"], segs(X0, y(state["row"]), parts, cw, size)))
            state["row"] += 1
            state["t"] += gap
        state["t"] += 0.5

    # 1 ─ whoami
    command("whoami")
    output([[("akmal", AMBER), (" — cs student @ ", FG), ("UiTM", BLUE), (", malaysia 🇲🇾", FG)]])
    # 2 ─ fetch
    command("akfetch --flex")
    logo = [
        "   .----------.  ",
        "   | >_     ● |  ",
        "   |          |  ",
        "   |  ‿‿‿‿‿‿  |  ",
        "   '----------'  ",
        "    __|____|__   ",
        "   [__________]  ",
        "                 ",
        "                 ",
    ]
    info = [
        [("akmal", AMBER), ("@", FG), ("uitm", BLUE)],
        [("──────────", DIM)],
        [("os      ", GREEN), ("linux (currently not broken)", FG)],
        [("role    ", GREEN), ("front-end · ui/ux · tiny computers", FG)],
        [("hobby   ", GREEN), ("fpv drones, flashing firmware \"to see\"", FG)],
        [("editor  ", GREEN), ("vscode + an unhealthy number of fonts", FG)],
        [("uptime  ", GREEN), ("powered by curiosity & caffeine", FG)],
        [("cat     ", GREEN), ("supervising (see below)", FG)],
        None,
    ]
    rows = []
    for l, inf in zip(logo, info):
        parts = [(l, ORANGE)] + (inf or [])
        rows.append(parts)
    start_row = state["row"]
    output(rows, gap=0.12)
    # colour swatches on the last info row
    sw_t = state["t"] - 0.5
    sw = "".join(f'<rect x="{X0 + len(logo[0]) * cw + i * 26}" y="{y(start_row + 8) - 13}" width="22" height="15" rx="3" fill="{c}"/>'
                 for i, c in enumerate([PINK, ORANGE, AMBER, GREEN, TEAL, BLUE, "#B39DDB", FG]))
    events.append((sw_t, sw))
    # 3 ─ make it work
    command("./make-it-work.sh --please")
    bar_row, bt = state["row"], state["t"]
    N = 24
    frames = [0, 2, 5, 6, 9, 13, 14, 14, 14, 17, 20, 22, 24]
    for i, f in enumerate(frames):
        on = bt + i * 0.16
        off = bt + (i + 1) * 0.16 if i < len(frames) - 1 else None
        pct = round(f / N * 100)
        bar = "█" * f + "░" * (N - f)
        line = segs(X0, y(bar_row), [("compiling vibes ", DIM), ("[", FG), (bar, TEAL if f < N else GREEN),
                                     ("] ", FG), (f"{pct:>3}%", AMBER)], cw, size)
        events.append((on, line, off))
    state["t"] = bt + len(frames) * 0.16 + 0.3
    state["row"] += 1
    output([[("✔ ", GREEN), ("it works. ", GREEN), ("nobody knows why. ", FG), ("shipping it.", DIM)]])
    # 4 ─ final prompt
    events.append((state["t"], segs(X0, y(state["row"]), prompt, cw, size)))
    cursor.append((state["t"], X0 + plen * cw, y(state["row"])))
    rows_total = state["row"] + 1
    T = round(state["t"] + 5.0, 2)
    H = Y0 + rows_total * lh + 10

    body = []
    for ev in events:
        on, el = ev[0], ev[1]
        off = ev[2] if len(ev) > 2 else None
        body.append(g(on, off, T, el))

    times = [c[0] for c in cursor]
    xs = ";".join(f"{c[1]:.1f}" for c in cursor)
    ys = ";".join(f"{c[2] - 14:.1f}" for c in cursor)
    cur = (f'<rect width="{cw:.1f}" height="17" fill="{ORANGE}" class="cur" x="{cursor[0][1]}" y="{cursor[0][2] - 14}">'
           f'<animate attributeName="x" values="{xs}" keyTimes="{kt(times, T)}" dur="{T}s" calcMode="discrete" repeatCount="indefinite"/>'
           f'<animate attributeName="y" values="{ys}" keyTimes="{kt(times, T)}" dur="{T}s" calcMode="discrete" repeatCount="indefinite"/>'
           f'</rect>')

    chrome = (f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="12" fill="{BG}" stroke="#30363D"/>'
              f'<path d="M1 36 V12 a11 11 0 0 1 11 -11 H{W - 12} a11 11 0 0 1 11 11 V36 Z" fill="{BG2}"/>'
              f'<line x1="1" y1="36" x2="{W - 1}" y2="36" stroke="#30363D"/>'
              f'<circle cx="22" cy="18.5" r="6" fill="#FF5F57"/><circle cx="42" cy="18.5" r="6" fill="#FEBC2E"/>'
              f'<circle cx="62" cy="18.5" r="6" fill="#28C840"/>'
              + txt(W / 2 - 13 * 7.2 / 2, 23, "akmal@uitm: ~", 7.2, DIM, 12))
    style = "text{white-space:pre}.cur{animation:b 1s steps(1) infinite}@keyframes b{50%{opacity:0}}"
    write("terminal.svg", svg(W, H, chrome + "".join(body) + cur, style))


# ───────────────────────── fpv osd ─────────────────────────
def osd():
    W, H = 900, 300
    cw, size = 9.0, 15
    cx, cy = W / 2, H / 2 + 6
    T = 30  # one 30s flight, then a fresh pack
    body = []

    # sky / ground haze behind a tilting horizon
    ladder = ""
    for p in (-2, -1, 1, 2):
        yy = -p * 38
        ladder += (f'<line x1="-60" y1="{yy}" x2="-22" y2="{yy}" stroke="{FG}" stroke-width="1.6" opacity=".55"/>'
                   f'<line x1="22" y1="{yy}" x2="60" y2="{yy}" stroke="{FG}" stroke-width="1.6" opacity=".55"/>'
                   + txt(66, yy + 5, f"{abs(p) * 10}", 8, FG, 12).replace("<text", '<text opacity=".55"'))
    horizon = (f'<g transform="translate({cx} {cy})"><g>'
               f'<animateTransform attributeName="transform" type="rotate" values="0;-9;-3;7;12;2;-6;0" '
               f'keyTimes="0;.12;.25;.4;.55;.7;.85;1" dur="11s" repeatCount="indefinite" calcMode="spline" '
               f'keySplines="{";".join([".45 0 .55 1"] * 7)}"/>'
               f'<g><animateTransform attributeName="transform" type="translate" values="0 0;0 14;0 -10;0 6;0 0" dur="7s" repeatCount="indefinite"/>'
               f'<rect x="-700" y="0" width="1400" height="400" fill="#2E9C89" opacity=".10"/>'
               f'<line x1="-700" y1="0" x2="-90" y2="0" stroke="{FG}" stroke-width="2"/>'
               f'<line x1="90" y1="0" x2="700" y2="0" stroke="{FG}" stroke-width="2"/>'
               f'{ladder}</g></g></g>')
    body.append(horizon)

    # crosshair
    body.append(f'<g stroke="{AMBER}" stroke-width="2.2" fill="none"><path d="M{cx - 34} {cy} h22 l12 12 l12 -12 h22"/>'
                f'<circle cx="{cx}" cy="{cy}" r="2.5" fill="{AMBER}"/></g>')

    # corners (static)
    body.append(segs(26, 38, [("◢ ", GREEN), ("ACRO", FG)], cw, size))
    body.append(segs(W - 26 - 11 * cw, 38, [("RSSI ", DIM), ("99", GREEN), (" ▂▄▆█", GREEN)], cw, size))
    body.append(segs(W - 26 - 11 * cw, 62, [("LQ   ", DIM), ("100%", GREEN)], cw, size))
    body.append(segs(26, H - 24, [("PILOT ", DIM), ("AKMAL", AMBER)], cw, size))

    # per-second readouts: timer, battery, current, altitude, speed
    rnd = random.Random(3)
    alt = 4.0
    for s in range(T):
        on, off = s, (s + 1 if s < T - 1 else None)
        v = 16.8 - s * 0.045 - (0.25 if s % 7 in (2, 3) else 0)
        a = 9 + 14 * abs(math.sin(s / 3.1)) + rnd.uniform(0, 3)
        alt = max(1.0, alt + rnd.uniform(-1.5, 2.2))
        spd = 30 + 45 * abs(math.sin(s / 4.0)) + rnd.uniform(0, 6)
        vcol = GREEN if v > 15.8 else AMBER
        el = (segs(26, 62, [("⚡ ", vcol), (f"{v:4.1f}V", vcol)], cw, size)
              + segs(26, 86, [("   ", FG), (f"{a:4.1f}A", FG)], cw, size)
              + segs(26, cy + 5, [("ALT ", DIM), (f"{alt:4.1f}m", FG)], cw, size)
              + segs(W - 26 - 10 * cw, cy + 5, [("SPD ", DIM), (f"{spd:3.0f}kmh", FG)], cw, size)
              + segs(W - 26 - 9 * cw, H - 24, [("⏱ ", AMBER), (f"00:{s:02d}", FG)], cw, size))
        body.append(g(on, off, T, el))

    # center bottom: armed + rotating pilot thoughts
    body.append(f'<g class="blink">{txt(cx - 5 * cw / 2, H - 52, "ARMED", cw, "#FF5F57", size)}</g>')
    msgs = [(0, 6, "send it."), (6, 12, "gap spotted. going through it."),
            (12, 17, "pid tune: still character development"), (17, 23, "that tree came out of nowhere"),
            (23, 30, "one more pack. just one.")]
    for on, off, m in msgs:
        body.append(g(on, off if off < T else None, T, txt(cx - len(m) * 8.4 / 2, H - 24, m, 8.4, AMBER, 14)))

    # occasional warning flash
    body.append(g(19.5, 22.5, T, f'<g class="fast">{txt(cx - 15 * cw / 2, 62, "! LOW BATTERY !", cw, "#FF5F57", size)}</g>'))
    body.append(g(22.5, 24.5, T, txt(cx - 23 * cw / 2, 62, "...nah, it's fine. ✓", cw, GREEN, size)))
    body.append(txt(cx - 18 * 7.2 / 2, 38, "~ flight log #042 ~", 7.2, DIM, 12))

    rnd2 = random.Random(11)
    noise = "".join(f'<rect x="0" y="{rnd2.uniform(0, H):.0f}" width="{W}" height="{rnd2.choice([1, 2, 3])}" fill="#fff" opacity="0">'
                    f'<animate attributeName="opacity" values="0;.10;0" dur="{rnd2.uniform(.12, .3):.2f}s" '
                    f'begin="{rnd2.uniform(0, 9):.2f}s" repeatCount="indefinite"/></rect>' for _ in range(6))

    style = ("text{white-space:pre}.blink{animation:bl 1s steps(1) infinite}.fast{animation:bl .35s steps(1) infinite}"
             "@keyframes bl{50%{opacity:0}}")
    frame = (f'<defs><clipPath id="c"><rect width="{W}" height="{H}" rx="14"/></clipPath>'
             f'<radialGradient id="v" cx="50%" cy="50%" r="72%"><stop offset=".5" stop-opacity="0"/>'
             f'<stop offset="1" stop-opacity=".85"/></radialGradient>'
             f'<pattern id="crt" width="3" height="3" patternUnits="userSpaceOnUse"><rect width="3" height="1" fill="#000" opacity=".35"/></pattern></defs>'
             f'<g clip-path="url(#c)"><rect width="{W}" height="{H}" fill="#0B1418"/>'
             + "".join(body) + noise +
             f'<rect width="{W}" height="{H}" fill="url(#crt)"/><rect width="{W}" height="{H}" fill="url(#v)"/></g>'
             f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="14" fill="none" stroke="#30363D"/>')
    write("fpv-osd.svg", svg(W, H, frame, style))


# ───────────────────────── cat ─────────────────────────
def cat():
    W, H = 640, 250
    cw, lh, size = 10.2, 21, 17
    face = {
        "idle": "( o.o )", "blink": "( -.- )", "left": "(o.o  )", "right": "(  o.o)",
        "judge": "( ¬_¬ )", "sleep": "( -.- )", "star": "( *.* )",
    }

    def kitty(f, tail, paw="  "):
        return [
            "    /\\_/\\       ",
            f"   {face[f]}      ",
            "    > ^ <       ",
            "   /     \\      ",
            f"  |{paw}     |{tail}",
            "  (__|_|__)     ",
        ]
    tails = [" ~~", "_/ ", " ~~", "\\_ "]
    # (seconds, face, status)
    seq = [
        (1.6, "idle", "cat.exe is watching..."),
        (0.18, "blink", "cat.exe is watching..."),
        (1.2, "idle", "cat.exe is watching..."),
        (0.9, "left", "cat.exe is reviewing your PR..."),
        (0.9, "right", "cat.exe is reviewing your PR..."),
        (2.2, "judge", "cat.exe is judging your code."),
        (0.18, "blink", "cat.exe is judging your code."),
        (1.4, "star", "cat.exe found a bug! (it was a fly)"),
        (3.6, "sleep", "cat.exe has fallen asleep."),
        (1.6, "idle", "productivity increased by 0%"),
    ]
    T = round(sum(s[0] for s in seq), 2)
    art_w = 16 * cw
    ax, ay = 70, 58
    body, t = [], 0.0
    for i, (d, f, status) in enumerate(seq):
        on, off = t, (t + d if i < len(seq) - 1 else None)
        # wag the tail inside each frame
        n = max(1, int(d / 0.3))
        inner = ""
        for k in range(n):
            ton = on + k * d / n
            toff = on + (k + 1) * d / n if (k < n - 1 or off is not None) else None
            tail = tails[(i + k) % len(tails)] if f != "sleep" else " ~~"
            inner += g(ton, toff, T, block(ax, ay, kitty(f, tail), cw, lh, FG, size))
        body.append(inner)
        body.append(g(on, off, T, txt(300, 150, status, 8.4, AMBER if f != "judge" else PINK, 14)))
        if f == "sleep":
            zs = "".join(f'<text x="{ax + 110 + k * 16}" y="{ay + 8 - k * 12}" fill="{BLUE}" font-size="{14 + k * 3}" '
                         f'class="z" style="animation-delay:{k * .5}s">z</text>' for k in range(3))
            body.append(g(on, off, T, zs))
        t += d

    # a little desk with a laptop the cat is guarding
    desk = block(300, 64, [
        " ________________ ",
        "|  > npm run dev |",
        "|  ERROR ERROR   |",
        "|________________|",
    ], 8.4, 18, DIM, 14)
    title = segs(300, 186, [("role: ", DIM), ("chief bug inspector", GREEN)], 8.4, 14)
    sub = segs(300, 208, [("bugs found: ", DIM), ("0", AMBER), ("   bugs caused: ", DIM), ("several", PINK)], 8.4, 14)
    ground = txt(40, 200, "‾" * 22, cw, "#30363D", size)
    style = ("text{white-space:pre}.z{animation:z 1.5s ease-in-out infinite;opacity:0}"
             "@keyframes z{0%{opacity:0;transform:translateY(6px)}50%{opacity:1}100%{opacity:0;transform:translateY(-10px)}}")
    bg = f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="14" fill="{BG}" stroke="#30363D"/>'
    write("cat.svg", svg(W, H, bg + desk + "".join(body) + ground + title + sub, style))


# ───────────────────────── divider ─────────────────────────
def divider():
    W, H = 900, 34
    cw, size = 9.0, 15
    unit = "·∙•●•∙·  "
    reps = int(W / (len(unit) * cw)) + 3
    s = unit * reps
    period = len(unit) * cw
    line = txt(0, 22, s, cw, "#fff", size)
    # the dots scroll inside a mask; the gradient underneath stays put
    body = (f'<defs><linearGradient id="dg" gradientUnits="userSpaceOnUse" x1="0" x2="{W}" y1="0" y2="0">'
            f'<stop offset="0" stop-color="{AMBER}" stop-opacity="0"/><stop offset=".2" stop-color="{AMBER}"/>'
            f'<stop offset=".5" stop-color="{BLUE}"/><stop offset=".8" stop-color="{GREEN}"/>'
            f'<stop offset="1" stop-color="{GREEN}" stop-opacity="0"/></linearGradient>'
            f'<mask id="m" maskUnits="userSpaceOnUse" x="0" y="0" width="{W}" height="{H}"><g>'
            f'<animateTransform attributeName="transform" type="translate" from="0 0" to="{-period} 0" dur="1.8s" repeatCount="indefinite"/>{line}</g></mask></defs>'
            f'<rect width="{W}" height="{H}" fill="url(#dg)" mask="url(#m)"/>')
    write("divider.svg", svg(W, H, body, "text{white-space:pre}"))


if __name__ == "__main__":
    hero(); terminal(); osd(); cat(); divider()
