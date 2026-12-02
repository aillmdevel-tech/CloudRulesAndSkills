#!/usr/bin/env python3
"""Visual gate for game projects that have references/ (Alex's order, 2026-12-02). stdlib only, fail-open.

  pre    PreToolUse: no visual edit until a reference frame was Read in this context window
  post   PostToolUse: remember viewed references / visual edits / files shown to Alex; warn on primitives
  stop   Stop: visual edits not yet shown to Alex -> block once and ask for a «reference | ours» sheet
  reset  SessionStart(compact|clear): pictures left the context, references must be viewed again

State: ~/.claude/state/visual_gate/<session>.json. Switch off for one run: VISUAL_GATE=off.
"""
import glob
import json
import os
import re
import sys

HOME = os.path.expanduser("~")
STATE = os.path.join(HOME, ".claude/state/visual_gate")
IMG = (".jpg", ".jpeg", ".png", ".webp", ".gif")
SHOWABLE = IMG + (".mp4", ".webm", ".html")
CODE = (".ts", ".tsx", ".js", ".jsx", ".mjs", ".css", ".html", ".glsl", ".vert", ".frag", ".py", ".lua", ".luau")
VISUAL = re.compile(r"\.(css|glsl|vert|frag)$|(ui|hud|render|vfx|fx|scene|world|map|model|art|mesh|material|light|post|camera|anim|level|style|screen|menu|loading)[^/]*\.|/(ui|render|vfx|art|world|scene|hud)/|blender", re.I)
PRIMITIVE = re.compile(r"\b(Box|Sphere|Cylinder|Cone|Capsule|Torus|Dodecahedron|Icosahedron)(Buffer)?Geometry\s*\(")
REFPATH = re.compile(r"/references/|/docs/style/|/(Roblox|Style|Promo|Design)Library/|/ReferenceNotes/", re.I)
HEREDOC = re.compile(r"<<-?\s*(['\"]?)(\w+)\1.*?\n\s*\2(?=\n|$)", re.S)
CD = re.compile(r"""(?:^|[;&|(\n]\s*)cd\s+(["']?)([^"';&|\n]+)\1""")
BLENDER = re.compile(
    r"""(?:^|[;&|(\n]|\bdo\s|\bthen\s)\s*(?:\w+=\S+\s+)*(?:\S*resource-run["']?\s+)?"""  # command position
    r"""(?:"[^"\n]*[Bb]lender"|'[^'\n]*[Bb]lender'|\S*[Bb]lender|"\$\{?BLENDER\w*\}?"|\$\{?BLENDER\w*\}?)"""
    r"""\s[^;&|\n]*?(?:-P|--python)\s+(?P<script>"[^"]+"|'[^']+'|\S+)""")
SKIP = ("/node_modules/", "/dist/", "/tests/", "/test/", "/.claude/", "/docs/", "/scratchpad/")


def state_path(sid):
    return os.path.join(STATE, re.sub(r"[^A-Za-z0-9_-]", "", sid or "nosession") + ".json")


def load(sid):
    try:
        with open(state_path(sid)) as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def save(sid, data):
    os.makedirs(STATE, exist_ok=True)
    with open(state_path(sid), "w") as f:
        json.dump(data, f)


def project_of(path):
    """Nearest parent that looks like a game project with references."""
    d = os.path.abspath(path)
    if not os.path.isdir(d):
        d = os.path.dirname(d)
    while d not in ("/", HOME, os.path.dirname(HOME)):
        if os.path.isdir(os.path.join(d, "references")) and any(
            os.path.exists(os.path.join(d, m)) for m in ("src", "package.json", "assets_src", "references/MEDIA.md")
        ):
            return d
        d = os.path.dirname(d)
    return None


def ref_frames(root):
    found = []
    for pat in ("references/storyboard/*/sheet.jpg", "references/storyboard/*/first2min.jpg", "docs/style/FROZEN.jpg",
                "references/storyboard/sheets/*", "references/screens/*", "references/screenshots/*", "references/**/*"):
        for p in sorted(glob.glob(os.path.join(glob.escape(root), pat), recursive=True)):
            if p.lower().endswith(IMG) and p not in found:
                found.append(p)
        if len(found) >= 6:
            break
    return found[:6]


def blender_run(cmd, cwd):
    """Paths to locate the project, only when the shell really starts Blender with a script.
    Text that merely mentions it (heredoc body, echo, JSON, grep pattern) does not count."""
    code = HEREDOC.sub("\n", cmd)
    m = BLENDER.search(code)
    if not m:
        return []
    base = cwd
    for c in CD.finditer(code[:m.start() + 1]):
        base = os.path.join(base, os.path.expanduser(c.group(2)))
    script = m.group("script").strip("\"'")
    return [os.path.join(base, os.path.expanduser(script)), base]


def targets(d):
    """(project root, label) when the tool call changes the look of a game with references."""
    tool, inp, cwd = d.get("tool_name", ""), d.get("tool_input") or {}, d.get("cwd") or os.getcwd()
    if tool in ("Edit", "Write"):
        fp = str(inp.get("file_path", ""))
        root = project_of(fp)
        if not root or not fp.lower().endswith(CODE):
            return None
        rel = "/" + os.path.relpath(fp, root)
        if any(s in rel for s in SKIP) or "/references/" in rel:
            return None
        return root, rel[1:]
    if tool == "Bash":
        found = blender_run(str(inp.get("command", "")), cwd)
        root = next((r for r in (project_of(p) for p in found) if r), None) if found else None
        return (root, "blender script") if root else None
    if tool == "mcp__blender__execute_blender_code":
        root = project_of(cwd)
        return (root, "blender scene") if root else None
    return None


def emit(obj):
    print(json.dumps(obj, ensure_ascii=False))


def pre(d):
    t = targets(d)
    if not t:
        return
    root, _ = t
    st = load(d.get("session_id"))
    if st.get("ref_seen"):
        return
    frames = ref_frames(root)
    if not frames:
        return
    emit({"hookSpecificOutput": {
        "hookEventName": "PreToolUse",
        "permissionDecision": "deny",
        "permissionDecisionReason": (
            "Визуальные ворота: в этом окне контекста ты ещё не смотрел референс проекта. Сначала открой через Read "
            "(один-два листа) и прочитай references/MEDIA.md:\n- " + "\n- ".join(frames)
            + "\nЗатем в одной-двух строках выпиши, что из кадра повторяешь, и повтори правку."
        ),
    }})


def post(d):
    sid, tool, inp = d.get("session_id"), d.get("tool_name", ""), d.get("tool_input") or {}
    st = load(sid)
    if tool == "Read":
        fp = str(inp.get("file_path", ""))
        if fp.lower().endswith(IMG) and REFPATH.search(fp):
            st["ref_seen"] = True
            save(sid, st)
        return
    if tool == "SendUserFile":
        if any(str(f).lower().endswith(SHOWABLE) for f in inp.get("files") or []):
            st["dirty"] = []
            st["asked"] = False
            save(sid, st)
        return
    t = targets(d)
    if not t:
        return
    root, label = t
    if label.startswith("blender") or VISUAL.search("/" + label):
        dirty = st.get("dirty") or []
        item = os.path.basename(root) + ": " + label
        if item not in dirty:
            dirty.append(item)
        st["dirty"] = dirty[-30:]
        st["asked"] = False
        save(sid, st)
    new = str(inp.get("new_string") or inp.get("content") or "")
    old = str(inp.get("old_string") or "")
    if tool in ("Edit", "Write") and len(PRIMITIVE.findall(new)) > len(PRIMITIVE.findall(old)):
        emit({"hookSpecificOutput": {"hookEventName": "PostToolUse", "additionalContext": (
            "Визуальные ворота: в " + label + " добавлена геометрия из примитива. Видимые модели (герой, NPC, предметы, "
            "декор, здания) делаются детально в Blender по кадру референса и грузятся GLB. Примитив годится для "
            "коллайдера, VFX или помеченной заглушки: если это видимый объект, замени моделью."
        )}})


def stop(d):
    sid = d.get("session_id")
    st = load(sid)
    dirty = st.get("dirty") or []
    if not dirty or st.get("asked") or d.get("stop_hook_active"):
        return
    st["asked"] = True
    save(sid, st)
    emit({"decision": "block", "reason": (
        "Визуальные ворота: визуал менялся (" + "; ".join(dirty[:6]) + "), а Alex его не видел. Сними кадр из игры или "
        "Blender с ракурса референса, собери лист «референс | у нас», посмотри его сам, перечисли отличия, отправь "
        "лист через SendUserFile и попроси согласовать. Если кадр снять сейчас нельзя, напиши это первой строкой и "
        "не называй работу готовой."
    )})


def reset(d):
    sid = d.get("session_id")
    st = load(sid)
    if st:
        st["ref_seen"] = False
        save(sid, st)


def main():
    if os.environ.get("VISUAL_GATE") == "off" or len(sys.argv) < 2:
        return
    try:
        data = json.load(sys.stdin)
        {"pre": pre, "post": post, "stop": stop, "reset": reset}[sys.argv[1]](data)
    except Exception as e:  # never break a session because of the gate
        print("visual_gate: " + repr(e), file=sys.stderr)


if __name__ == "__main__":
    main()
