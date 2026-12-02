from pathlib import Path

p = Path(__file__).with_name("build_install_guide.py")
t = p.read_text(encoding="utf-8")
repl = {
    "—": "-",
    "–": "-",
    "•": "-",
    "…": "...",
    "“": "'",
    "”": "'",
    "‘": "'",
    "’": "'",
    "×": "x",
    "→": "->",
    "≥": ">=",
    "≤": "<=",
}
for a, b in repl.items():
    t = t.replace(a, b)
p.write_text(t, encoding="utf-8")
print("sanitized")
