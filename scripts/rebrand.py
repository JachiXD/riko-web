"""One-off edit: her name is Yae, and the blurred glass panels go away.

The page drew six `backdrop-filter: blur(...)` panels over a WebGL canvas that
repaints every frame, so the compositor re-blurred the animated canvas behind
each panel on every frame. Measured on the live page that held her render loop
to ~4 fps (60 fps with the filters off), which is what made her movement look
wrong. The panels keep their dark translucent fill; only the live blur is gone.

Run from the repository root: python3 scripts/rebrand.py
"""

from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent.parent


def edit(path, pairs):
    p = ROOT / path
    text = p.read_text(encoding="utf-8")
    for old, new, want in pairs:
        found = text.count(old)
        if found != want:
            sys.exit(f"{path}: expected {want}x {old[:60]!r}, found {found}")
        text = text.replace(old, new)
    p.write_text(text, encoding="utf-8")


# ── her name ────────────────────────────────────────────────────────────────
edit("index.html", [
    ("<title>Riko</title>", "<title>Yae</title>", 1),
    ('<span class="brand-name">Riko</span>', '<span class="brand-name">Yae</span>', 1),
    ('placeholder="Type to Riko…"', 'placeholder="Type to Yae…"', 1),
    ('aria-label="Message Riko"', 'aria-label="Message Yae"', 1),
    ("Waking Riko up…", "Waking Yae up…", 1),
    ("Initializing Riko…", "Initializing Yae…", 1),
    # app.js gains an import, so its URL has to change with it.
    ("./app.js?v=34", "./app.js?v=35", 1),
])

edit("app.src.js", [
    ("showLine('Riko'", "showLine('Yae'", 6),
    ("'Riko is talking.'", "'Yae is talking.'", 1),
    ("'Riko could not start.'", "'Yae could not start.'", 1),
])

edit("persona.js", [
    ("  name: 'Riko',", "  name: 'Yae',", 1),
    ("with Riko: she won", "with Yae: she won", 1),
    ("on Riko's quiz", "on Yae's quiz", 1),
])

edit("brain.js", [
    ("'You are Riko, a warm", "'You are Yae, a warm", 1),
    ("`I am Riko${", "`I am Yae${", 1),
])

edit("server/worker.mjs", [
    ("You are Riko:", "You are Yae:", 1),
    ("Your name is Riko.", "Your name is Yae.", 1),
    ("<title>Riko API</title>", "<title>Yae API</title>", 1),
    ("<h1>Riko API</h1>", "<h1>Yae API</h1>", 1),
])

edit("app.js", [("./app.src.js?v=33", "./app.src.js?v=34", 1)])

# ── the blur that cost her the frame rate ───────────────────────────────────
index = ROOT / "index.html"
css = index.read_text(encoding="utf-8")
css, blurred = re.subn(r"[ \t]*-webkit-backdrop-filter:[^\n]*\n", "", css)
css, blurred2 = re.subn(r"[ \t]*backdrop-filter:[^\n]*\n", "", css)
if blurred != 6 or blurred2 != 6:
    sys.exit(f"index.html: expected 6 backdrop-filter pairs, removed {blurred2}/{blurred}")

# Without the blur the panels are the only thing separating her from the text,
# so give the message line a little more body.
for old, new in [
    ("rgba(50, 27, 74, .80), rgba(22, 12, 36, .74)",
     "rgba(40, 22, 58, .90), rgba(18, 10, 30, .86)"),
    ("rgba(48, 26, 72, .72), rgba(24, 12, 38, .66)",
     "rgba(40, 22, 58, .88), rgba(20, 10, 32, .82)"),
]:
    if old not in css:
        sys.exit(f"index.html: missing panel fill {old!r}")
    css = css.replace(old, new)
index.write_text(css, encoding="utf-8")

# ── a HiDPI screen should not have to shade four times the pixels ───────────
edit("avatar.js", [
    ("renderer.setPixelRatio(Math.min(devicePixelRatio, 2));",
     "renderer.setPixelRatio(Math.min(devicePixelRatio, 1.5));", 1),
])

# ── nothing user-facing may still call her Riko ─────────────────────────────
for path in ["index.html", "app.src.js", "persona.js", "brain.js", "server/worker.mjs"]:
    text = (ROOT / path).read_text(encoding="utf-8")
    leftovers = [line.strip() for line in text.splitlines() if "Riko" in line]
    leftovers = [
        line for line in leftovers
        if "riko.vrm" not in line
        and not line.startswith(("//", "/*", "*", "<!--"))
    ]
    if leftovers:
        sys.exit(f"{path}: still says Riko:\n  " + "\n  ".join(leftovers))

print("rebranded to Yae and removed", blurred2 + blurred, "backdrop-filter lines")
