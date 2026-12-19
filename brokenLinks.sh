python3 - <<'EOF'
import os, re, pathlib

root = pathlib.Path(".")
pages = {p.stem.lower(): p for p in root.rglob("*.md")}
all_files = {str(p).lower() for p in root.rglob("*") if ".git" not in p.parts}

md_link = re.compile(r'\[[^\]]*\]\(([^)]+)\)')
wiki_link = re.compile(r'\[\[([^\]|]+)(?:\|[^\]]+)?\]\]')

broken = []
for md in sorted(root.rglob("*.md")):
    if ".git" in md.parts:
        continue
    text = md.read_text(encoding="utf-8", errors="ignore")
    for target in md_link.findall(text):
        target = target.split("#")[0].strip()
        if not target or target.startswith(("http://", "https://", "mailto:")):
            continue
        resolved = (md.parent / target)
        if not resolved.exists() and target.lower() not in pages and f"{target.lower()}.md" not in all_files:
            broken.append((str(md), target, "md link"))
    for target in wiki_link.findall(text):
        name = target.strip().replace(" ", "-").lower()
        if name not in pages and target.strip().lower() not in pages:
            broken.append((str(md), target, "wiki link"))

if not broken:
    print("No broken internal links found.")
else:
    for src, target, kind in broken:
        print(f"{src}: broken {kind} -> {target}")
EOF
