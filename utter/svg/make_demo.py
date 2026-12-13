"""utter README demo: a Mac desktop where the user dictates a prompt to a coding agent in
Terminal, then clicks a chat app behind it and dictates a message there.

Writes dictation-desktop.svg. CSS animation only. The capsule's geometry and colours come
from crates/utter-app/src/{indicator,macos/indicator}.rs. Apps are generic look-alikes:
no third-party logos. Text appears at once when the key is let go, as utter pastes it.
"""
import html, sys

OUT = sys.argv[1]
W, H = 1000, 625
LOOP = 14.0
MENU_H = 25
SANS = '-apple-system, BlinkMacSystemFont, "SF Pro Text", "Segoe UI", Helvetica, Arial, sans-serif'
MONO = 'ui-monospace, "SF Mono", Menlo, Consolas, monospace'
A = lambda f: f.replace('"', "&quot;")
css = []
_n = [0]


def pct(s):
    return f"{max(0.0, min(s, LOOP)) / LOOP * 100:.2f}%"


def new(prefix):
    _n[0] += 1
    return f"{prefix}{_n[0]}"


def shown(on, off=LOOP - .3, fade=0.0):
    c = new("v")
    if fade:
        frames = (f"0%, {pct(on)} {{ opacity: 0; }} {pct(on + fade)}, {pct(off - fade)} {{ opacity: 1; }} "
                  f"{pct(off)}, 100% {{ opacity: 0; }}")
        css.append(f".{c} {{ opacity: 0; animation: {c} {LOOP}s linear infinite; }} @keyframes {c} {{ {frames} }}")
    else:
        css.append(f".{c} {{ opacity: 0; animation: {c} {LOOP}s steps(1) infinite; }} "
                   f"@keyframes {c} {{ 0% {{ opacity: 0; }} {pct(on)} {{ opacity: 1; }} {pct(off)} {{ opacity: 0; }} }}")
    return c


def moves(points):
    c = new("m")
    frames = " ".join(f"{pct(t)} {{ transform: translate({x}px, {y}px); }}" for t, x, y in points)
    css.append(f".{c} {{ animation: {c} {LOOP}s ease-in-out infinite; }} @keyframes {c} {{ {frames} }}")
    return c


def esc(t):
    return html.escape(t)


def text(x, y, t, size=13, fill="#1d1d1f", weight=None, font=None, anchor=None, cls=None, extra=""):
    a = f' font-weight="{weight}"' if weight else ""
    a += f' font-family="{A(font)}"' if font else ""
    a += f' text-anchor="{anchor}"' if anchor else ""
    a += f' class="{cls}"' if cls else ""
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}"{a} xml:space="preserve"{extra}>{t}</text>'


def logo(x, y, size, colour):
    u = size / 100
    p = lambda px, py: f"{x + px * u:.2f},{y + (100 - py) * u:.2f}"
    out = (f'<path d="M{p(22, 86)} L{p(22, 42)} A{28 * u:.2f},{28 * u:.2f} 0 0 0 {p(78, 42)} M{p(78, 86)} '
           f'L{p(78, 14)}" fill="none" stroke="{colour}" stroke-width="{12 * u:.2f}" stroke-linecap="round"/>')
    for bx, bh in [(36, 16), (50, 30), (64, 20)]:
        out += (f'<rect x="{x + (bx - 4) * u:.2f}" y="{y + (100 - 54 - bh / 2) * u:.2f}" width="{8 * u:.2f}" '
                f'height="{bh * u:.2f}" rx="{4 * u:.2f}" fill="{colour}"/>')
    return out


def mix(a, b, f):
    return "#%02x%02x%02x" % tuple(round(x + (y - x) * f) for x, y in zip(a, b))


# ------------------------------------------------------------------ the pieces
def capsule(down, up, scale=1.15):
    """utter's capsule while the key is held; gone the moment the text is pasted."""
    s = scale
    cw, ch = 170 * s, 38 * s
    x, y = W / 2 - cw / 2, H - 34 - ch
    bars = ""
    for i in range(9):
        bx = x + (97 + (i - 4) * 12 - 2) * s
        bars += (f'<rect class="bar" x="{bx:.1f}" y="{y + ch / 2 - 10 * s:.1f}" width="{4 * s:.1f}" '
                 f'height="{20 * s:.1f}" rx="{2 * s:.1f}" fill="{mix((24, 150, 160), (150, 140, 255), i / 8)}" '
                 f'style="animation-delay:{-(i * 0.37 % 1.1):.2f}s"/>')
    return (f'<g class="{shown(down, up + .12, fade=.12)}" filter="url(#lift)">'
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{cw:.1f}" height="{ch:.1f}" rx="{ch / 2:.1f}" '
            f'fill="rgba(28,28,32,.94)" stroke="#464650" stroke-width="1.2"/>'
            f'{logo(x + 11 * s, y + (ch - 24 * s) / 2, 24 * s, "#fff")}{bars}</g>')


def key_badge(down, up):
    x, y = W - 222, MENU_H + 16
    return (f'<g class="{shown(down, up)}"><rect x="{x}" y="{y}" width="204" height="40" rx="10" '
            f'fill="rgba(20,20,24,.8)"/><rect x="{x + 10}" y="{y + 8}" width="66" height="24" rx="6" fill="#f4f4f6"/>'
            + text(x + 43, y + 25, "right ⌥", 13, "#222", anchor="middle")
            + text(x + 88, y + 25, "held · speaking", 13, "#fff") + '</g>')


def wifi(x, y, c):
    out = ""
    # Three arcs over a dot, each a 90-degree slice of a circle centred on the dot.
    for r in (7.5, 5, 2.5):
        d = r * 0.7071
        out += f'<path d="M{x - d:.2f} {y - d:.2f} A{r} {r} 0 0 1 {x + d:.2f} {y - d:.2f}" fill="none" stroke="{c}" stroke-width="1.5" stroke-linecap="round"/>'
    return out + f'<circle cx="{x}" cy="{y}" r="1.2" fill="{c}"/>'


def battery(x, y, c):
    return (f'<rect x="{x}" y="{y}" width="24" height="11.5" rx="3.2" fill="none" stroke="{c}" stroke-opacity=".55"/>'
            f'<rect x="{x + 2}" y="{y + 2}" width="17" height="7.5" rx="1.6" fill="{c}"/>'
            f'<path d="M{x + 25.5} {y + 4} v3.5" stroke="{c}" stroke-opacity=".55" stroke-width="1.6" stroke-linecap="round"/>')


def menu_bar(apps):
    c = "#1d1d1f"
    out = f'<rect width="{W}" height="{MENU_H}" fill="rgba(246,246,248,.62)"/>'
    for name, menus, on, off in apps:
        out += f'<g class="{shown(on, off)}">' + text(16, 17, name, 13, c, weight="700")
        x = 26 + len(name) * 8.9
        for m in menus:
            out += text(round(x), 17, m, 13, c)
            x += len(m) * 7.4 + 19
        out += '</g>'
    x = W - 14
    out += text(x, 17, "Mon 13 Dec  9:41", 13, c, anchor="end")
    out += battery(W - 162, 7, c)
    out += wifi(W - 182, 17.5, c)
    # Control centre: two pills.
    out += (f'<rect x="{W - 214}" y="8" width="13" height="5" rx="2.5" fill="none" stroke="{c}" stroke-width="1.4"/>'
            f'<rect x="{W - 214}" y="13.5" width="13" height="5" rx="2.5" fill="none" stroke="{c}" stroke-width="1.4"/>'
            f'<circle cx="{W - 210.5}" cy="10.5" r="1.6" fill="{c}"/><circle cx="{W - 204.5}" cy="16" r="1.6" fill="{c}"/>')
    out += f'<circle cx="{W - 238}" cy="11.5" r="4.6" fill="none" stroke="{c}" stroke-width="1.6"/><path d="M{W - 234.6} 15 l3.4 3.4" stroke="{c}" stroke-width="1.7" stroke-linecap="round"/>'
    out += logo(W - 272, 4.5, 16, c)  # utter's own menu bar icon
    return out


def chrome(x, y, w, h, dark, title=None, lights_on=True, titlebar_h=28, titlebar_fill=None, title_fill=None):
    """A window frame: shadow, body, title bar, traffic lights, hairline border."""
    bg = "#1e1e1e" if dark else "#ffffff"
    tb = titlebar_fill or ("#2b2b2b" if dark else "#ececec")
    out = (f'<g filter="url(#win)"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{bg}"/></g>'
           f'<path d="M{x} {y + 10} a10 10 0 0 1 10 -10 h{w - 20} a10 10 0 0 1 10 10 v{titlebar_h - 10} h-{w} z" fill="{tb}"/>'
           f'<path d="M{x} {y + titlebar_h + .5} h{w}" stroke="{"#000" if dark else "#d6d6d6"}" stroke-opacity="{.6 if dark else 1}"/>')
    if title:
        out += text(x + w / 2, y + 18.5, esc(title), 13, title_fill or ("#b4b4b4" if dark else "#4d4d4d"),
                    weight="600", anchor="middle")
    for i, col in enumerate(["#ff5f57", "#febc2e", "#28c840"]):
        fill = col if lights_on else ("#4b4b4f" if dark else "#d6d6d8")
        out += f'<circle cx="{x + 18 + i * 20}" cy="{y + 14}" r="6" fill="{fill}" stroke="rgba(0,0,0,.12)" stroke-width=".5"/>'
    out += f'<rect x="{x + .5}" y="{y + .5}" width="{w - 1}" height="{h - 1}" rx="9.5" fill="none" stroke="{"#000" if dark else "#000"}" stroke-opacity="{.55 if dark else .18}"/>'
    return out


# ------------------------------------------------------------------- Terminal
def terminal(x, y, w, h, paste_at, prompt, active_until):
    m = 13
    lh = 19
    cw = 7.83  # SF Mono 13 px advance
    out = chrome(x, y, w, h, True, "shop — claude — 82×24")
    # Inactive lights once the chat app is in front.
    out += f'<g class="{shown(active_until)}">' + "".join(
        f'<circle cx="{x + 18 + i * 20}" cy="{y + 14}" r="6" fill="#4b4b4f"/>' for i in range(3)) + '</g>'
    tx, ty = x + 14, y + 52
    out += text(tx, ty, "<tspan fill=\"#5fd7a7\">~/projects/shop</tspan> <tspan fill=\"#8a8a8a\">%</tspan> claude", m, "#e5e5e5", font=MONO)
    # Welcome box (coral border, as the agent draws it).
    bx, by, bw = tx, ty + 14, w - 28
    out += f'<rect x="{bx}" y="{by}" width="{bw}" height="{lh * 4 + 6}" rx="6" fill="none" stroke="#d97757" stroke-width="1.2"/>'
    out += text(bx + 12, by + 22, "<tspan fill=\"#d97757\">✻</tspan> Welcome to <tspan font-weight=\"700\">Claude Code</tspan>!", m, "#e5e5e5", font=MONO)
    out += text(bx + 30, by + 22 + lh * 1.3, "/help for help, /status for your current setup", m, "#8a8a8a", font=MONO)
    out += text(bx + 30, by + 22 + lh * 2.6, "cwd: ~/projects/shop", m, "#8a8a8a", font=MONO)
    ty2 = by + lh * 4 + 6 + 28
    out += text(tx + 2, ty2, " ※ Tip: press Esc twice to edit your previous message", m, "#6f6f6f", font=MONO)
    # Prompt box.
    py = ty2 + 18
    out += f'<rect x="{bx}" y="{py}" width="{bw}" height="{lh + 16}" rx="6" fill="none" stroke="#6b6b6b" stroke-width="1.2"/>'
    out += text(bx + 12, py + 23, "&gt;", m, "#e5e5e5", font=MONO)
    px = bx + 12 + cw * 2
    out += f'<g class="{shown(0, paste_at)}"><rect class="blink" x="{px}" y="{py + 10}" width="8" height="17" fill="#d0d0d0"/></g>'
    end = px + cw * len(prompt) + 1
    out += (f'<g class="{shown(paste_at)}">' + text(px, py + 23, esc(prompt), m, "#e5e5e5", font=MONO)
            + f'<rect class="blink" x="{end}" y="{py + 10}" width="8" height="17" fill="#d0d0d0"/></g>')
    out += text(bx + 4, py + lh + 36, "  ? for shortcuts", 12, "#6f6f6f", font=MONO)
    return out


# ------------------------------------------------------------------- chat app
SIDE = "#22252e"


def avatar(x, y, initial, colour, size=34):
    return (f'<rect x="{x}" y="{y}" width="{size}" height="{size}" rx="8" fill="{colour}"/>'
            + text(x + size / 2, y + size * .66, initial, size * .44, "#fff", weight="700", anchor="middle"))


def chat(x, y, w, h, front, paste_at=None, message=""):
    side = 196
    out = chrome(x, y, w, h, False, None, lights_on=front, titlebar_h=38, titlebar_fill=SIDE)
    if not front:
        out += "".join(f'<circle cx="{x + 18 + i * 20}" cy="{y + 14}" r="6" fill="#4a4d57"/>' for i in range(3))
    # Search field in the title bar.
    out += (f'<rect x="{x + w / 2 - 150}" y="{y + 8}" width="300" height="22" rx="6" fill="#3a3e4a"/>'
            + text(x + w / 2 - 130, y + 23.5, "Search Team", 12, "#a7abb6")
            + f'<circle cx="{x + w / 2 - 140}" cy="{y + 18.5}" r="4" fill="none" stroke="#a7abb6" stroke-width="1.4"/>')
    # Sidebar.
    out += (f'<path d="M{x} {y + 38} h{side} v{h - 38} h-{side - 10} a10 10 0 0 1 -10 -10 z" fill="{SIDE}"/>'
            + text(x + 16, y + 64, "Team", 15, "#fff", weight="700")
            + f'<path d="M{x + 16} {y + 78} h{side - 32}" stroke="#3a3e4a"/>')
    rows = [("Threads", None, False), ("Drafts", None, False), (None, None, False),
            ("Channels", "h", False), ("# general", None, False), ("# design", None, True),
            ("# releases", None, False), (None, None, False), ("Direct messages", "h", False),
            ("● Maya Lin", None, False), ("● Sam Ortiz", None, False)]
    ry = y + 100
    for label, kind, active in rows:
        if label is None:
            ry += 8
            continue
        if active:
            out += f'<rect x="{x + 8}" y="{ry - 15}" width="{side - 16}" height="22" rx="5" fill="#3d6df2"/>'
        colour = "#fff" if active else ("#8d92a0" if kind == "h" else "#c9ccd4")
        if label.startswith("●"):
            label = f'<tspan fill="#2fb67c">●</tspan>{esc(label[1:])}'
        else:
            label = esc(label)
        out += text(x + 18, ry, label, 12.5 if kind == "h" else 13.5, colour, weight="600" if kind == "h" or active else None)
        ry += 23
    # Channel header.
    mx = x + side
    out += (text(mx + 18, y + 64, "# design", 15, "#1d1d1f", weight="700")
            + text(mx + 96, y + 64, "Dark mode, screens and specs", 12.5, "#86868b")
            + f'<path d="M{mx} {y + 78} h{w - side}" stroke="#e5e5ea"/>')
    # Day divider and messages.
    out += (f'<path d="M{mx + 18} {y + 104} h{w - side - 36}" stroke="#e5e5ea"/>'
            f'<rect x="{mx + (w - side) / 2 - 30}" y="{y + 94}" width="60" height="20" rx="10" fill="#fff" stroke="#e5e5ea"/>'
            + text(mx + (w - side) / 2, y + 108, "Today", 11.5, "#555", weight="600", anchor="middle"))
    msgs = [("Maya Lin", "M", "#e8833a", "9:36", "Are we still on for the dark mode review today?"),
            ("Sam Ortiz", "S", "#2f9e6e", "9:37", "Yes, screens are in the shared folder.")]
    my = y + 132
    for name, ini, col, at, body in msgs:
        out += avatar(mx + 18, my, ini, col)
        out += text(mx + 62, my + 13, f'{esc(name)}  <tspan font-weight="400" fill="#86868b" font-size="11.5">{at}</tspan>', 13.5, "#1d1d1f", weight="700")
        out += text(mx + 62, my + 32, esc(body), 13.5, "#1d1d1f")
        my += 54
    # Composer.
    cx, cy, cw_ = mx + 16, y + h - 96, w - side - 32
    out += (f'<rect x="{cx}" y="{cy}" width="{cw_}" height="80" rx="9" fill="#fff" stroke="{"#9aa0ad" if front else "#c7c7cc"}" stroke-width="{1.4 if front else 1}"/>')
    tools = "B   I   S   ⌁   ≡   ⋮≡   ‹›"
    out += text(cx + 12, cy + 20, tools, 12.5, "#8e8e93", weight="700")
    out += f'<path d="M{cx} {cy + 30} h{cw_}" stroke="#ededf0"/>'
    if front:
        out += f'<g class="{shown(0, paste_at)}">' + text(cx + 12, cy + 52, "Message #design", 13.5, "#8e8e93") + '</g>'
        out += (f'<g class="{shown(0, paste_at)}"><rect class="blink" x="{cx + 11}" y="{cy + 39}" width="1.6" height="17" fill="#1d1d1f"/></g>')
        out += (f'<g class="{shown(paste_at)}">' + text(cx + 12, cy + 52, esc(message) + '<tspan class="blink" fill="#1d1d1f">▏</tspan>', 13.5, "#1d1d1f") + '</g>')
    else:
        out += text(cx + 12, cy + 52, "Message #design", 13.5, "#8e8e93")
    out += text(cx + 12, cy + 72, "+    Aa    ☺    @", 13, "#8e8e93")
    out += (f'<rect x="{cx + cw_ - 40}" y="{cy + 56}" width="30" height="20" rx="5" fill="{"#2f9e6e" if front else "#e5e5ea"}"/>'
            f'<path d="M{cx + cw_ - 30} {cy + 66} h10 m-4 -4 l4 4 l-4 4" stroke="#fff" stroke-width="1.6" fill="none" stroke-linecap="round"/>')
    return out


def pointer(cls):
    return (f'<g class="{cls}"><path d="M0 0 L0 17 L4.5 13 L7.5 20 L10 19 L7 12 L13 12 Z" fill="#111" '
            f'stroke="#fff" stroke-width="1.3" stroke-linejoin="round"/></g>')


# ------------------------------------------------------------------ the story
k1_down, k1_up = 1.0, 3.6
paste1 = k1_up + .1
switch = 5.6
k2_down, k2_up = 6.8, 9.6
paste2 = k2_up + .1

tx, ty, tw, th = 46, 58, 590, 400
cx, cy, cw, ch = 372, 120, 590, 430
# The composer of the chat window, where the pointer clicks to bring it forward.
click_x, click_y = cx + 196 + 120, cy + ch - 46

body = (
    '<defs>'
    '<linearGradient id="wp" x1="0" y1="0" x2="1" y2="1">'
    '<stop offset="0" stop-color="#1f3a6e"/><stop offset=".45" stop-color="#5a4f9c"/>'
    '<stop offset=".8" stop-color="#c0789a"/><stop offset="1" stop-color="#f0a77f"/></linearGradient>'
    '<radialGradient id="glow" cx=".75" cy=".2" r=".6"><stop offset="0" stop-color="#fff" stop-opacity=".18"/>'
    '<stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>'
    '<filter id="win" x="-8%" y="-8%" width="116%" height="124%"><feDropShadow dx="0" dy="18" stdDeviation="20" '
    'flood-opacity=".38"/></filter>'
    '<filter id="lift" x="-20%" y="-40%" width="140%" height="200%"><feDropShadow dx="0" dy="6" stdDeviation="8" '
    'flood-opacity=".35"/></filter>'
    '</defs>'
    f'<rect width="{W}" height="{H}" fill="url(#wp)"/><rect width="{W}" height="{H}" fill="url(#glow)"/>'
)
body += menu_bar([("Terminal", ["Shell", "Edit", "View", "Window", "Help"], 0, switch),
                  ("Team", ["File", "Edit", "View", "Go", "Window", "Help"], switch, LOOP - .3)])
body += chat(cx, cy, cw, ch, front=False)                                   # behind, inactive
body += terminal(tx, ty, tw, th, paste1, "Add a dark mode toggle to the settings page.", switch)
body += (f'<g class="{shown(switch, fade=.0)}">'                             # clicked: in front
         + chat(cx, cy, cw, ch, front=True, paste_at=paste2,
                message="Dark mode is ready for review this afternoon.") + '</g>')
body += capsule(k1_down, k1_up) + capsule(k2_down, k2_up)
body += key_badge(k1_down, k1_up) + key_badge(k2_down, k2_up)
body += pointer(moves([(0, 520, 360), (4.4, 520, 360), (switch - .15, click_x, click_y),
                       (switch + .5, click_x, click_y), (switch + 1.1, click_x + 40, click_y - 120),
                       (LOOP - .4, click_x + 40, click_y - 120), (LOOP, 520, 360)]))
body += (f'<g class="{shown(switch - .1, switch + .25)}"><circle cx="{click_x + 2}" cy="{click_y + 2}" r="13" '
         f'fill="none" stroke="rgba(255,255,255,.95)" stroke-width="2"/></g>')

svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="{A(SANS)}" role="img" aria-label="utter on a Mac: hold Right Option and speak; the prompt is pasted into a coding agent in Terminal, then a message into a chat app">
<title>utter: hold Right Option, speak, let go: the text is pasted where you are typing</title>
<style>
  .bar {{ transform-box: fill-box; transform-origin: center; animation: talk .55s ease-in-out infinite alternate; }}
  @keyframes talk {{ from {{ transform: scaleY(.15); }} to {{ transform: scaleY(1); }} }}
  .blink {{ animation: blink 1.05s steps(1) infinite; }}
  @keyframes blink {{ 50% {{ opacity: 0; }} }}
  {chr(10).join(css)}
</style>
{body}
</svg>
"""
open(f"{OUT}/dictation-desktop.svg", "w").write(svg)
print("ok")
