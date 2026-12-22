"""Write SCRIPT_<PART>.md from the narrated lines in <part>/s0*.py:  .venv/bin/python make_script.py part2"""
import ast, pathlib, re, sys

part = sys.argv[1]
name = f"Real data · Part {part[4:]}" if part.startswith("data") else part.capitalize()
out = [f"# Disaster Sentinel — {name} narration script", "", "voice: Kokoro `am_michael` · 1920×1080 @ 60 fps", ""]
for f in sorted(pathlib.Path(part).glob("s0*.py")):
    tree = ast.parse(f.read_text())
    doc = (ast.get_docstring(tree) or f.stem).split("—", 1)[-1].strip().rstrip(".")
    out += [f"## {f.stem[1:3].lstrip('0')} · {doc}", ""]
    lines = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and getattr(node.func, "attr", "") == "line" and node.args:
            try:
                lines.append((node.lineno, re.sub(r"[\[\]]", "", ast.literal_eval(node.args[0]))))
            except Exception:
                pass
    out += [x for _, t in sorted(lines) for x in (f"- {t}", "")]
pathlib.Path(f"SCRIPT_{part.upper()}.md").write_text("\n".join(out))
print("wrote", f"SCRIPT_{part.upper()}.md")
