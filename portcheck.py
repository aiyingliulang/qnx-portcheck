"""Offline source review for QNX SDP 8.0."""
import argparse
import json
import os
import re
from html import escape
from pathlib import Path

from rules import RULES, WEIGHT, CC

IGNORE = {".git", ".svn", "node_modules", "build", "__pycache__", "CMakeFiles"}
SOURCE = {".c", ".cc", ".cpp", ".cxx", ".h", ".hh", ".hpp", ".hxx", ".ipp", ".inl"}
TOKEN = re.compile(r'''//[^\n]*|/\*[\s\S]*?(?:\*/|\Z)|"(?:\\.|[^"\\\n])*"|'(?:\\.|[^'\\\n])*' ''', re.X)
INCLUDE = re.compile(r'^\s*#\s*include\s*[<"]([^>"]+)[>"]', re.M)
BUILD_TOKEN = re.compile(r'"(?:\\.|[^"\\\n])*"|#[^\n]*')


def blank(token):
    return re.sub(r"[^\n]", " ", token)


def matches(source, build=False):
    """Yield one match per rule per line, retaining original character offsets."""
    if build:
        views = {"build": BUILD_TOKEN.sub(
            lambda m: blank(m[0]) if m[0].startswith("#") else m[0], source)}
    else:
        clean = TOKEN.sub(lambda m: blank(m[0]) if m[0].startswith("/") else m[0], source)
        code = TOKEN.sub(lambda m: blank(m[0]), clean)
        views = {"call": code, "code": code}
        headers = list(INCLUDE.finditer(clean))
        strings = [m for m in TOKEN.finditer(clean) if m[0].startswith('"')]
    lines = source.split("\n")
    hits = []
    for rule in RULES:
        if rule.kind in views:
            offsets = (m.start() for m in re.finditer(rule.pattern, views[rule.kind]))
        elif not build and rule.kind == "header":
            offsets = (m.start(1) for m in headers if re.fullmatch(rule.pattern, m[1]))
        elif not build and rule.kind == "path":
            offsets = (m.start() for m in strings if re.match(rule.pattern, m[0][1:-1]))
        else:
            continue
        last = 0
        line = 1
        previous = 0
        for offset in offsets:
            line += source.count("\n", previous, offset)
            previous = offset
            if line != last:
                hits.append((line, rule, lines[line-1].strip()[:200]))
            last = line
    return sorted(hits)


def scan(root, output=None):
    findings, skipped = [], []
    files = 0

    def error(exc):
        skipped.append(str(Path(exc.filename).relative_to(root)))

    for base, dirs, names in os.walk(root, onerror=error):
        folder = Path(base)
        dirs[:] = sorted(d for d in dirs if d not in IGNORE and folder/d != output
                         and not (folder/d).is_symlink())
        for name in sorted(names):
            path = folder/name
            build = name.lower() in {"cmakelists.txt", "makefile", "gnumakefile"} or path.suffix in {".cmake", ".mk"}
            if not build and path.suffix.lower() not in SOURCE:
                continue
            if path.is_symlink() or not path.is_file():
                continue
            rel = path.relative_to(root).as_posix()
            try:
                source = path.read_text(encoding="utf-8-sig")
            except (OSError, UnicodeError):
                skipped.append(rel)
                continue
            if "\0" in source:
                skipped.append(rel)
                continue
            files += 1
            for line, rule, excerpt in matches(source, build):
                findings.append(dict(file=rel, line=line, excerpt=excerpt, rule=rule.id,
                                     severity=rule.severity, action=rule.action, url=rule.reference))
    penalties = {f["rule"]: WEIGHT[f["severity"]] for f in findings}
    return dict(schema=1, target="QNX SDP 8.0", project=root.name, files=files,
                score=max(0, 100-sum(penalties.values())) if files else None,
                penalties=penalties, skipped=skipped, findings=findings)


def summary(data):
    score = "N/A" if data["score"] is None else str(data["score"]) + "/100"
    return (f"{score}  |  {data['files']} files  |  {len(data['findings'])} findings"
            f"  |  {len(data['penalties'])} rules  |  {len(data['skipped'])} skipped")


def location(f):
    return f"{f['file']}:{f['line']}"


def terminal(data):
    print("QNX SDP 8.0  /  " + data["project"])
    print(summary(data))
    for path in data["skipped"]:
        print("Skipped", path)
    for f in data["findings"]:
        print(f"{f['severity']:6} {f['rule']}  {location(f)}  {f['excerpt']}")
        print("    " + f["action"])
    print("Static review only. Validate with SDP 8.0 and a target image.")


STYLE = """
*{box-sizing:border-box}body{margin:0;background:#eff4f6;color:#102e42;font:17px/1.5 sans-serif}
main{max-width:1130px;margin:auto;padding:36px}header{background:#103047;color:white;
padding:28px 36px;border-radius:16px;border-left:9px solid #25ceb1}
h1{font-size:36px;margin:6px 0}small{color:#6be7ce;letter-spacing:3px;font-weight:bold}
article{background:white;border-radius:12px;margin:14px 0;padding:20px 26px;overflow-wrap:anywhere}
b{display:inline-block;padding:3px 10px;border-radius:6px;background:#e1ecfc;color:#254980;
font: bold 15px monospace;margin-right:14px}.high{background:#ffe5df;color:#a42c1a}
.medium{background:#fff0cb;color:#855305}code{display:block;background:#f1f5f7;padding:9px 14px;
margin:12px 0;font-size:16px}a{color:#006c62;font-weight:bold;margin-left:10px}
p{color:#476173}"""


def html(data):
    cards = []
    for item in data["findings"]:
        f = {k: escape(str(v)) for k, v in item.items()}
        cards.append(f"""<article><b class="{f['severity']}">{f['severity'].upper()} · {f['rule']}</b>
        <strong>{escape(location(item))}</strong><code>{f['excerpt']}</code>
        {f['action']} <a href="{f['url']}">QNX docs ↗</a></article>""")
    skipped = "".join("<p>Skipped " + escape(path) + "</p>" for path in data["skipped"])
    return f"""<!doctype html><html lang="en"><meta charset="utf-8">
    <meta name="viewport" content="width=device-width,initial-scale=1">
    <title>QNX PortCheck</title><style>{STYLE}</style><main>
    <header><small>PORTCHECK &nbsp; / &nbsp; QNX SDP 8.0</small>
    <h1>{escape(data['project'])}</h1>{summary(data)}</header>
    <p>Static review · Each distinct rule costs 12 (high), 6 (medium) or 2 (low).
    Verify on the target.</p>{skipped}{''.join(cards) or '<article>No matches recorded.</article>'}
    </main></html>"""


def checklist(data):
    rows = ["# QNX SDP 8.0 porting checklist", "", summary(data), "",
            f"- [ ] Initialize SDP 8.0 and confirm the [qcc variant]({CC}) in qnx.cmake."]
    for path in data["skipped"]:
        rows.append(f"- [ ] Inspect skipped input `{path}`.")
    for key in sorted(data["penalties"], key=lambda k: -data["penalties"][k]):
        group = [f for f in data["findings"] if f["rule"] == key]
        first = group[0]
        rows.append(f"- [ ] **{key} {first['severity']}** {first['action']} [Reference]({first['url']})")
        rows.extend("  - `" + location(f) + "`" for f in group)
    rows += ["- [ ] Configure a fresh CMake build with qnx.cmake and inspect the link line.",
             "- [ ] Deploy to a matching QNX 8.0 image and test behavior under load.", ""]
    return "\n".join(rows)


def write(data, out):
    out.mkdir(parents=True, exist_ok=True)
    outputs = {"report.json": json.dumps(data, indent=2) + "\n", "report.html": html(data),
               "PORTING-CHECKLIST.md": checklist(data),
               "qnx.cmake": Path(__file__).with_name("toolchain.cmake.in").read_text(encoding="utf8")}
    for name, body in outputs.items():
        with (out/name).open("x", encoding="utf8") as stream:
            stream.write(body)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument("-o", "--out", type=Path, help="New or empty report directory")
    args = parser.parse_args()
    root = args.project.resolve()
    if not root.is_dir():
        parser.error("project must be a directory")
    out = args.out.resolve() if args.out else None
    try:
        if out and out.exists() and (not out.is_dir() or any(out.iterdir()) or out == root):
            parser.error("choose a new or empty output directory outside the project root itself")
        data = scan(root, out)
        terminal(data)
        if out:
            write(data, out)
    except OSError as exc:
        parser.error(str(exc))
    return 0 if data["files"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
