"""Makes utter's README demos: dictation.svg and terminal.svg (animated, CSS only).

Capsule geometry and colours come from crates/utter-app/src/{indicator,macos/indicator}.rs:
170x38 pt, fill rgba(28,28,32,.94), rim rgb(70,70,80), 9 bars 4 pt wide at a 12 pt pitch
centred at x=97, 3..20 pt tall, teal (24,150,160) -> indigo (150,140,255); logo at x=23.
"""
import html, sys

OUT = sys.argv[1]
T = 10  # seconds per loop


def pct(s):
    return f"{s / T * 100:.2f}%"


def mix(a, b, f):
    return "#%02x%02x%02x" % tuple(round(x + (y - x) * f) for x, y in zip(a, b))


# ---------------------------------------------------------------- dictation.svg
W, H = 720, 360
S = 1.5  # capsule scale
CAP_W, CAP_H = 170 * S, 38 * S
CAP_X, CAP_Y = (W - CAP_W) / 2, H - CAP_H - 26
SENTENCE = "Let's move the design review to Thursday afternoon."
KEY_DOWN, KEY_UP, TYPED, TYPE_END, FADE = 1.0, 4.4, 5.0, 6.6, 9.3

bars = []
for i in range(9):
    x = CAP_X + (97 + (i - 4) * 12 - 2) * S
    colour = mix((24, 150, 160), (150, 140, 255), i / 8)
    delay = -(i * 0.37 % 1.1)
    bars.append(
        f'<rect class="bar" x="{x:.1f}" y="{CAP_Y + CAP_H / 2 - 10 * S:.1f}" width="{4 * S}" '
        f'height="{20 * S}" rx="{2 * S}" fill="{colour}" style="animation-delay:{delay:.2f}s, 0s"/>'
    )
dots = "".join(
    f'<circle class="dot" cx="{CAP_X + (85 + j * 12) * S:.1f}" cy="{CAP_Y + CAP_H / 2:.1f}" r="{3 * S}" '
    f'fill="#fff" style="animation-delay:{j * 0.15:.2f}s, 0s"/>'
    for j in range(3)
)


def logo(x, y, size, colour):
    u = size / 100
    p = lambda px, py: f"{x + px * u:.2f},{y + (100 - py) * u:.2f}"
    bowl = f"M{p(22, 86)} L{p(22, 42)} A{28 * u:.2f},{28 * u:.2f} 0 0 0 {p(78, 42)} M{p(78, 86)} L{p(78, 14)}"
    out = f'<path d="{bowl}" fill="none" stroke="{colour}" stroke-width="{12 * u:.2f}" stroke-linecap="round"/>'
    for bx, bh in [(36, 16), (50, 30), (64, 20)]:
        out += (f'<rect x="{x + (bx - 4) * u:.2f}" y="{y + (100 - 54 - bh / 2) * u:.2f}" '
                f'width="{8 * u:.2f}" height="{bh * u:.2f}" rx="{4 * u:.2f}" fill="{colour}"/>')
    return out


text_x, text_y = 64, 128
dictation = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="utter dictation: hold Right Option, speak, let go, and the text is typed where the cursor is">
<title>utter: hold Right Option, speak, let go</title>
<style>
  text {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif; }}
  .capsule {{ opacity: 0; animation: capsule {T}s linear infinite; }}
  @keyframes capsule {{ 0%, {pct(KEY_DOWN)} {{ opacity: 0; }} {pct(KEY_DOWN + .15)}, {pct(TYPED - .1)} {{ opacity: 1; }} {pct(TYPED)}, 100% {{ opacity: 0; }} }}
  .bars {{ animation: bars {T}s steps(1) infinite; }}
  @keyframes bars {{ 0% {{ opacity: 1; }} {pct(KEY_UP)} {{ opacity: 0; }} 100% {{ opacity: 0; }} }}
  .dots {{ opacity: 0; animation: dots {T}s steps(1) infinite; }}
  @keyframes dots {{ 0% {{ opacity: 0; }} {pct(KEY_UP)} {{ opacity: 1; }} {pct(TYPED)} {{ opacity: 0; }} }}
  .bar {{ transform-box: fill-box; transform-origin: center; animation: talk .55s ease-in-out infinite alternate, none; }}
  @keyframes talk {{ from {{ transform: scaleY(.15); }} to {{ transform: scaleY(1); }} }}
  .dot {{ animation: pulse .6s ease-in-out infinite alternate, none; }}
  @keyframes pulse {{ from {{ opacity: .25; }} to {{ opacity: 1; }} }}
  .typed {{ animation: type {T}s steps({len(SENTENCE)}) infinite; }}
  @keyframes type {{ 0%, {pct(TYPED)} {{ width: 0; }} {pct(TYPE_END)}, 100% {{ width: {W}px; }} }}
  .sentence {{ animation: fade {T}s linear infinite; }}
  @keyframes fade {{ 0%, {pct(FADE)} {{ opacity: 1; }} 100% {{ opacity: 0; }} }}
  .caret {{ animation: caret {T}s linear infinite, blink 1s steps(1) infinite; }}
  @keyframes caret {{ 0%, {pct(TYPED)} {{ transform: translateX(0); }} {pct(TYPE_END)} {{ transform: translateX(var(--end)); }} {pct(FADE)}, 99.9% {{ transform: translateX(var(--end)); opacity: 1; }} 100% {{ transform: translateX(0); }} }}
  @keyframes blink {{ 50% {{ opacity: 0; }} }}
  .key {{ animation: key {T}s steps(1) infinite; }}
  @keyframes key {{ 0% {{ transform: translateY(0); }} {pct(KEY_DOWN)} {{ transform: translateY(3px); }} {pct(KEY_UP)} {{ transform: translateY(0); }} }}
  .keyface {{ animation: keyface {T}s steps(1) infinite; }}
  @keyframes keyface {{ 0% {{ fill: #fdfdfd; }} {pct(KEY_DOWN)} {{ fill: #d9ecf0; }} {pct(KEY_UP)} {{ fill: #fdfdfd; }} }}
  .hint {{ animation: hint {T}s steps(1) infinite; }}
  @keyframes hint {{ 0% {{ opacity: 0; }} {pct(KEY_DOWN)} {{ opacity: 1; }} {pct(KEY_UP)} {{ opacity: 0; }} }}
</style>
<defs>
  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#e9eef5"/><stop offset="1" stop-color="#dfe3f3"/></linearGradient>
  <clipPath id="reveal"><rect class="typed" x="{text_x}" y="{text_y - 30}" width="0" height="44"/></clipPath>
  <filter id="shadow" x="-10%" y="-10%" width="120%" height="130%"><feDropShadow dx="0" dy="6" stdDeviation="10" flood-opacity=".14"/></filter>
</defs>
<rect width="{W}" height="{H}" rx="16" fill="url(#bg)"/>
<g filter="url(#shadow)">
  <rect x="32" y="28" width="{W - 64}" height="{H - 150}" rx="12" fill="#fff"/>
</g>
<rect x="32" y="28" width="{W - 64}" height="34" rx="12" fill="#f4f5f8"/>
<rect x="32" y="50" width="{W - 64}" height="12" fill="#f4f5f8"/>
<circle cx="54" cy="45" r="6" fill="#ff5f57"/><circle cx="74" cy="45" r="6" fill="#febc2e"/><circle cx="94" cy="45" r="6" fill="#28c840"/>
<text x="{W / 2}" y="50" text-anchor="middle" font-size="13" fill="#888">Untitled</text>
<g class="sentence">
  <text x="{text_x}" y="{text_y}" font-size="22" fill="#1d1d1f" clip-path="url(#reveal)">{html.escape(SENTENCE)}</text>
</g>
<rect class="caret" x="{text_x - 2}" y="{text_y - 21}" width="2" height="27" fill="#1d1d1f" style="--end: 498px"/>
<g class="key">
  <rect x="{W - 172}" y="{H - 128}" width="118" height="46" rx="9" fill="#c5c9d3"/>
  <rect class="keyface" x="{W - 172}" y="{H - 131}" width="118" height="44" rx="9" fill="#fdfdfd" stroke="#c5c9d3"/>
  <text x="{W - 113}" y="{H - 103}" text-anchor="middle" font-size="16" fill="#333">right ⌥</text>
</g>
<text class="hint" x="{W - 113}" y="{H - 64}" text-anchor="middle" font-size="13" fill="#555">holding… speak</text>
<g class="capsule">
  <rect x="{CAP_X}" y="{CAP_Y}" width="{CAP_W}" height="{CAP_H}" rx="{CAP_H / 2}" fill="rgba(28,28,32,.94)" stroke="#464650" stroke-width="1.5"/>
  {logo(CAP_X + (23 - 12) * S, CAP_Y + (CAP_H - 24 * S) / 2, 24 * S, "#ffffff")}
  <g class="bars">{''.join(bars)}</g>
  <g class="dots">{dots}</g>
</g>
</svg>
"""
open(f"{OUT}/dictation.svg", "w").write(dictation)

# ---------------------------------------------------------------- terminal.svg
TT = 14  # seconds per loop
LINES = [  # (time it appears, kind, text): real output, with the home folder shown as ~
    (0.6, "cmd", "utter status"),
    (1.9, "out", ["utter      ", ("●", "#3fb950"), " running (pid 74671)"]),
    (1.9, "out", ["at login   ", ("●", "#3fb950"), " enabled"]),
    (1.9, "out", "dictation  on — Microphone ✓ · Input Monitoring ✓ · Accessibility ✓"),
    (1.9, "out", "utter 0.1.0 (build 583988cdec4c): ready"),
    (1.9, "out", "  model      parakeet-unified-en-0.6b-Q8_0, loaded, on the GPU"),
    (1.9, "out", "  busy       no"),
    (1.9, "out", "  speed      202 ms per second of audio, over the last 50 jobs"),
    (1.9, "out", "  socket     ~/.utter/utter.sock"),
    (3.4, "cmd", "utter transcribe tests/golden/public/1284-1181-0007.wav"),
    (6.2, "out", "she poured into the dish a quantity from each of these bottles."),
    (7.4, "cmd", "utter clients add myapp"),
    (9.0, "out", "Client 'myapp' added. Its token is in ~/.utter/clients/myapp.token (readable only by you)."),
    (9.0, "out", "The app reads that file and sends `Authorization: Bearer <token>`; see docs/integration.md."),
]
TW, LH, TOP = 880, 22, 62
TH = TOP + LH * len(LINES) + 30


def tp(s):
    return f"{s / TT * 100:.2f}%"


rows, style = [], []
for n, (at, kind, text) in enumerate(LINES):
    y = TOP + LH * n
    cls = f"l{n}"
    if kind == "cmd":
        chars = len(text)
        dur = min(1.6, 0.045 * chars)
        rows.append(
            f'<text x="24" y="{y}" class="{cls}"><tspan fill="#7ee787">❯</tspan> </text>'
            f'<clipPath id="c{n}"><rect class="w{n}" x="44" y="{y - 16}" width="0" height="22"/></clipPath>'
            f'<text x="44" y="{y}" class="{cls}" clip-path="url(#c{n})" fill="#e6edf3">{html.escape(text)}</text>'
        )
        style.append(f".w{n} {{ animation: w{n} {TT}s steps({chars}) infinite; }} "
                     f"@keyframes w{n} {{ 0%, {tp(at)} {{ width: 0; }} {tp(at + dur)}, 100% {{ width: {TW}px; }} }}")
    else:
        parts = text if isinstance(text, list) else [text]
        spans = "".join(
            f'<tspan fill="{p[1]}">{html.escape(p[0])}</tspan>' if isinstance(p, tuple) else html.escape(p)
            for p in parts
        )
        colour = "#e6edf3" if n == 10 else "#9da7b3"
        rows.append(f'<text x="24" y="{y}" class="{cls}" fill="{colour}" xml:space="preserve">{spans}</text>')
    style.append(f".{cls} {{ opacity: 0; animation: {cls} {TT}s steps(1) infinite; }} "
                 f"@keyframes {cls} {{ 0% {{ opacity: 0; }} {tp(at)} {{ opacity: 1; }} {tp(TT - .4)} {{ opacity: 0; }} }}")

terminal = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{TW}" height="{TH}" viewBox="0 0 {TW} {TH}" role="img" aria-label="utter in a terminal: utter status, utter transcribe on a sample clip, utter clients add">
<title>utter in a terminal</title>
<style>
  text {{ font-family: ui-monospace, "SF Mono", Menlo, Consolas, monospace; font-size: 14px; white-space: pre; }}
  {chr(10).join(style)}
</style>
<rect width="{TW}" height="{TH}" rx="12" fill="#0d1117"/>
<rect width="{TW}" height="34" rx="12" fill="#161b22"/><rect y="22" width="{TW}" height="12" fill="#161b22"/>
<circle cx="22" cy="17" r="6" fill="#ff5f57"/><circle cx="42" cy="17" r="6" fill="#febc2e"/><circle cx="62" cy="17" r="6" fill="#28c840"/>
<text x="{TW / 2}" y="22" text-anchor="middle" fill="#8b949e" style="font-size:12px">~/utter</text>
{chr(10).join(rows)}
</svg>
"""
open(f"{OUT}/terminal.svg", "w").write(terminal)
print("ok")
