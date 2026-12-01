"""One-off edit: make the animation use her own rig, and fix the leg coupling.

Her hands were the one part of the body the motion layer never touched, so they
sat in the model's straight, splayed bind pose the whole time. `applyFingers`
already exists in rig.js for exactly this and was simply never called, so her
fingers now get the relaxed half-curl it describes.

The legs were also being driven by the hip roll instead of her weight shift:
`applyLegs(rig, shift, knee)` received the hips' rotation as its `shift`
argument, so the knees and ankles leaned with the hips rather than with the side
she was resting on.

Every file that changed gets its cache-busting version bumped along the import
chain, so the page never runs a half-old, half-new copy of the rig.

Run from the repository root: python3 scripts/patch-animation.py
"""

from pathlib import Path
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


# ── her hands and her weight ────────────────────────────────────────────────
edit("motion.js", [
    (
        "const BODY = 0.32;",
        "const BODY = 0.42;",
        1,
    ),
    (
        "import {\n  clamp, envelope, resetChannels, mixChannels,\n"
        "  GESTURES, SPEECH_POOL, IDLE_POOL, LISTEN_POOL, THINK_POOL, EXCITED_POOL,\n"
        "} from './gestures.js?v=30';",
        "import {\n  clamp, envelope, resetChannels, mixChannels,\n"
        "  GESTURES, SPEECH_POOL, IDLE_POOL, LISTEN_POOL, THINK_POOL, EXCITED_POOL,\n"
        "} from './gestures.js?v=30';\n"
        "import { applyFingers } from './rig.js?v=30';",
        1,
    ),
    (
        "    av.handShape[side] = { spread: c.spread, curl: c.curl };\n  }\n",
        "    av.handShape[side] = { spread: c.spread, curl: c.curl };\n  }\n\n"
        "  // Her fingers are part of the pose too. Left alone they keep the model's\n"
        "  // straight, splayed bind pose, which is what made the hands look stiff.\n"
        "  applyFingers(av.fingers, av.handShape, av.time, av.gestureSeed);\n",
        1,
    ),
])

edit("avatar.js", [
    (
        "    // Her hands are out of frame in every close framing, and busy fingers are\n"
        "    // the first thing that makes a still body look wrong, so they stay relaxed.\n"
        "    applyLegs(this.rig, hipRoll, this.channels.legs.knee);",
        "    // The fingers are posed by the motion layer; the legs take her weight\n"
        "    // shift, so the knees and ankles follow the hip she is resting on.\n"
        "    applyLegs(this.rig, this.channels.legs.shift, this.channels.legs.knee);",
        1,
    ),
    # motion.js changed, so the import that names it has to change too.
    ("'./motion.js?v=30'", "'./motion.js?v=31'", 1),
])

# ── carry the new versions up the import chain ──────────────────────────────
edit("app.src.js", [("'./avatar.js?v=30'", "'./avatar.js?v=31'", 1)])
edit("app.js", [("./app.src.js?v=34", "./app.src.js?v=35", 1)])
edit("index.html", [("./app.js?v=35", "./app.js?v=36", 1)])

print("animation patched: fingers, weight shift, versions bumped")
