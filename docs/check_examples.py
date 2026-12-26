"""Compare the tables and config examples of the pages with the source files.

Standard library only. It reads the source as text or AST, never imports it.
"""
import ast
import json
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PKG = ROOT / "ovos_media_plugin_chromecast"
DOCS = ROOT / "docs"
failures = []


def check(label, got, want):
    print(f"compared: {label}")
    if got != want:
        failures.append(f"{label}\n  pages:  {got}\n  source: {want}")


def read(path):
    return path.read_text(encoding="utf-8")


def rows(page, header):
    """Body rows of every table whose first header cell is `header`."""
    out, inside = [], False
    for line in read(page).splitlines():
        if not line.startswith("|"):
            inside = False
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if cells[0] == header:
            inside = True
        elif inside and not cells[0].startswith(":--"):
            out.append(cells)
    return out


def ticks(text):
    return re.findall(r"`([^`]+)`", text)


def json_blocks(page):
    return [json.loads(b) for b in re.findall(r"```json\n(.*?)```", read(page), re.S)]


project = tomllib.loads(read(ROOT / "pyproject.toml"))["project"]
media = ast.parse(read(PKG / "media.py"))
audio = ast.parse(read(PKG / "audio.py"))
ccast = ast.parse(read(PKG / "ccast.py"))

# entry points
points = {(group, name, obj)
          for group, entries in project["entry-points"].items()
          for name, obj in entries.items()}
points |= {("console_scripts", n, o) for n, o in project["scripts"].items()}
check("entry points (configuration.md)",
      {tuple(ticks(" ".join(r))) for r in rows(DOCS / "configuration.md", "Group")},
      points)

# dependencies
deps = [r for r in rows(DOCS / "requirements.md", "Item") if r[0] == "Python dependencies"]
check("dependencies (requirements.md)", ticks(deps[0][1]), project["dependencies"])

# config keys that media.py reads
keys = set()
for node in ast.walk(media):
    if isinstance(node, ast.Subscript) and ast.unparse(node.value) == "self.config":
        keys.add(node.slice.value)
    if isinstance(node, ast.Call) and ast.unparse(node.func) == "self.config.get":
        keys.add(node.args[0].value)
check("plugin keys (configuration.md)",
      {ticks(r[0])[0] for r in rows(DOCS / "configuration.md", "Key")}, keys)
check("keys (README.md)",
      {ticks(r[0])[0] for r in rows(ROOT / "README.md", "Key")}, keys | {"module"})

# what the autoconfigure command writes for one device
auto = ast.parse(read(PKG / "autoconfigure.py"))
env = {"d": "Living Room TV"}
written = {}
for node in ast.walk(auto):
    if not isinstance(node, ast.Assign):
        continue
    target = node.targets[0]
    if isinstance(target, ast.Name) and target.id == "normd":
        env["normd"] = eval(ast.unparse(node.value), {}, env)
    elif isinstance(target, ast.Subscript) and isinstance(node.value, ast.Dict) and node.value.keys:
        path = []
        while isinstance(target, ast.Subscript):
            path.insert(0, target.slice)
            target = target.value
        level = written
        for part in path[:-1]:
            level = level.setdefault(part.value, {})
        level[eval(ast.unparse(path[-1]), {}, env)] = eval(ast.unparse(node.value), {}, env)
check("autoconfigure output (configuration.md)",
      json_blocks(DOCS / "configuration.md")[0], written)

# hand-written config examples
groups = {"audio_players": "opm.media.audio", "video_players": "opm.media.video"}
types = []
for node in ast.walk(audio):
    if isinstance(node, ast.Compare) and isinstance(node.ops[0], ast.In) \
            and isinstance(node.comparators[0], ast.List):
        types = [e.value for e in node.comparators[0].elts]
for page in (ROOT / "README.md", DOCS / "legacy-audio.md"):
    for block in json_blocks(page):
        for section, group in groups.items():
            for entry in block.get("media", {}).get(section, {}).values():
                check(f"module and identifier ({page.name})",
                      (entry["module"] in project["entry-points"][group], "identifier" in entry),
                      (True, True))
        for entry in block.get("Audio", {}).get("backends", {}).values():
            check(f"legacy type and identifier ({page.name})",
                  (entry["type"] in types, "identifier" in entry), (True, True))

# legacy reference table
legacy = {r[0]: ticks(r[1]) for r in rows(DOCS / "legacy-audio.md", "Item")}
legacy_points = project["entry-points"]["mycroft.plugin.audioservice"]
check("legacy types", legacy["Accepted `type` values"], types)
check("legacy entry point",
      {legacy["Entry-point name"][0]: legacy["Module"][0]}, legacy_points)

# playback events and handlers
events = {n.attr for n in ast.walk(media)
          if isinstance(n, ast.Attribute) and ast.unparse(n.value) == "PlaybackEvent"}
handlers = {n.value.attr for n in ast.walk(media)
            if isinstance(n, ast.Assign)
            and ast.unparse(n.targets[0]).startswith("MediaStatusListener.")}
table = rows(DOCS / "events.md", "Event")
check("events (events.md)", {ticks(r[0])[0] for r in table}, events)
check("handlers (events.md)", {ticks(r[2])[0] for r in table}, handlers)
states = {c.value for n in ast.walk(ccast) if isinstance(n, ast.Compare)
          and ast.unparse(n.left) in ("status.player_state", "status.idle_reason")
          for c in ast.walk(n.comparators[0])
          if isinstance(c, ast.Constant) and isinstance(c.value, str)}
check("device states (events.md)",
      {t for r in table for t in ticks(r[1]) if t.isupper()}, states)

# legacy event table: which events give no call
handled = {n.attr for f in ast.walk(audio)
           if isinstance(f, ast.FunctionDef) and f.name == "_on_chromecast_event"
           for n in ast.walk(f)
           if isinstance(n, ast.Attribute) and ast.unparse(n.value) == "PlaybackEvent"}
table = rows(DOCS / "legacy-audio.md", "Event")
check("legacy events listed", {ticks(r[0])[0] for r in table}, events)
check("legacy events with a call",
      {ticks(r[0])[0] for r in table if r[1] != "no call"}, handled)

# values in the requirements table
values = {r[0]: ticks(r[1]) for r in rows(DOCS / "requirements.md", "Item")}
schemes, mime, flags = [], [], {}
for node in ast.walk(media):
    if isinstance(node, ast.FunctionDef) and node.name == "supported_uris":
        schemes = next([e.value for e in r.value.elts] for r in ast.walk(node)
                       if isinstance(r, ast.Return) and r.value.elts)
    if isinstance(node, ast.BoolOp) and ast.unparse(node).startswith("guess_type"):
        mime = [node.values[-1].value]
    if isinstance(node, ast.Assign) and ast.unparse(node.targets[0]) in ("can_seek", "can_pause"):
        flags[node.targets[0].id] = f"{node.targets[0].id} = {node.value.value}"
check("URI schemes", values["URI schemes"], schemes)
check("MIME fallback", values["MIME type"][-1:], mime)
check("seek flag", values["Seek"], [flags["can_seek"]])
check("pause flag", values["Pause"], [flags["can_pause"]])

# each "Where" cell of the limits names a class or a method of the package
names = set()
for tree in (media, audio, ccast):
    for cls in (n for n in tree.body if isinstance(n, ast.ClassDef)):
        names.add(cls.name)
        names |= {f"{cls.name}.{f.name}" for f in cls.body if isinstance(f, ast.FunctionDef)}
where = {ticks(r[1])[0] for r in rows(DOCS / "limits.md", "Limit")}
check("limit locations (limits.md)", where - names, set())

# the index names every page
check("pages in index.md",
      set(re.findall(r"\]\(([a-z0-9-]+\.md)\)", read(DOCS / "index.md"))),
      {p.name for p in DOCS.glob("*.md")} - {"index.md"})

# pairs, not only sets: ccast.py names the event of each callback in a comment
callbacks = {n.targets[0].attr: n.value.attr for n in ast.walk(media)
             if isinstance(n, ast.Assign)
             and ast.unparse(n.targets[0]).startswith("MediaStatusListener.")}
of_event = {event: callbacks[name] for name, event in re.findall(
    r"(\w+_callback) = None  # (\w+)", read(PKG / "ccast.py"))}
table = rows(DOCS / "events.md", "Event")
check("event and handler (events.md)",
      {ticks(r[0])[0]: ticks(r[2])[0] for r in table}, of_event)
reasons = {n.test.values[1].comparators[0].value: callbacks[n.body[0].test.attr]
           for n in ast.walk(ccast)
           if isinstance(n, ast.If) and "status.idle_reason ==" in ast.unparse(n.test)}
check("idle_reason and handler (events.md)",
      {ticks(r[1])[2]: ticks(r[2])[0] for r in table if "idle_reason" in r[1]}, reasons)


# legacy calls of each event, with no stop() and after a stop()
def calls(nodes):
    return [f"{c.func.attr}({', '.join('None' if isinstance(a, ast.Constant) else 'name' for a in c.args)})"
            for n in nodes for c in ast.walk(n)
            if isinstance(c, ast.Call)
            and ast.unparse(c.func) in ("self.ocp_error", "self._track_start_callback")]


body = next(f.body for f in ast.walk(audio)
            if isinstance(f, ast.FunctionDef) and f.name == "_on_chromecast_event")
branches = {ast.unparse(s.test): s for s in body if isinstance(s, ast.If)}
start = calls(branches["event == PlaybackEvent.TRACK_START"].body)
error = calls(branches["event == PlaybackEvent.ERROR"].body)
end = calls(body[body.index(branches["self._host_stopped"]) + 1:])
ending = next(s for test, s in branches.items() if test.startswith("event not in"))
want = {event: [[], []] for event in events}
want["TRACK_START"] = [start, []]
want |= {e.attr: [end, []] for e in ending.test.comparators[0].elts}
want["ERROR"] = [error + end, error]
check("legacy calls (legacy-audio.md)",
      {ticks(r[0])[0]: [ticks(r[1]), ticks(r[2])]
       for r in rows(DOCS / "legacy-audio.md", "Event")}, want)

# defaults
active = [json.dumps(n.args[1].value) for n in ast.walk(audio)
          if isinstance(n, ast.Call) and len(n.args) == 2
          and ast.unparse(n.args[0]) == "'active'"]
check("active default (legacy-audio.md)", legacy["`active` default"], active)
required = {c.left.value for n in ast.walk(media)
            if isinstance(n, ast.If) and isinstance(n.body[0], ast.Raise)
            for c in ast.walk(n.test)
            if isinstance(c, ast.Compare) and isinstance(c.ops[0], ast.NotIn)}
for page in (ROOT / "README.md", DOCS / "configuration.md"):
    check(f"required keys ({page.name})",
          {ticks(r[0])[0] for r in rows(page, "Key") if r[1] == "none (required)"} - {"module"},
          required)

check("legacy entry-point group", legacy["Entry-point group"],
      [g for g, e in project["entry-points"].items() if e == legacy_points])
cell = {r[0]: r[1] for r in rows(DOCS / "legacy-audio.md", "Item")}["Keys"]
check("required keys (legacy-audio.md)", cell,
      ", ".join(f"`{key}` (required)" for key in sorted(required)))

for failure in failures:
    print(f"DIFFERENCE: {failure}")
print(f"differences: {len(failures)}")
sys.exit(1 if failures else 0)
