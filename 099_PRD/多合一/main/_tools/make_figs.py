# -*- coding: utf-8 -*-
"""Batch: every mermaid block -> SKU{n}-fig{nn}_{slug}.drawio/.png in main/."""
import io, os, re, sys, glob, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mm2dio

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # .../多合一/main
DRAWIO = r"C:\Program Files\draw.io\draw.io.exe"


def blocks_with_context(path):
    lines = io.open(path, encoding="utf-8").read().splitlines()
    out = []
    heading = ""
    i = 0
    while i < len(lines):
        s = lines[i].strip()
        if s.startswith("#"):
            heading = s.lstrip("#").strip()
        if s == "```mermaid":
            j = i + 1
            while j < len(lines) and not lines[j].startswith("```"):
                j += 1
            out.append((heading, lines[i + 1:j]))
            i = j
        i += 1
    return out


def slug(heading):
    t = re.sub(r'^\d+(\.\d+)*\s*', '', heading)
    t = t.replace("（", "(").replace("）", ")")
    t = re.sub(r'[（(].*?[)）]', '', t)
    t = re.sub(r'[^\u4e00-\u9fa5A-Za-z0-9]+', '', t)
    return (t or "图")[:10]


def export(name, xml):
    p = os.path.join(BASE, name + ".drawio")
    io.open(p, "w", encoding="utf-8").write(xml)
    png = os.path.join(BASE, name + ".png")
    r = subprocess.run([DRAWIO, "-x", "-f", "png", "-s", "2", "-o", png, p, "--no-sandbox"],
                       capture_output=True, text=True)
    ok = os.path.exists(png)
    print(("  OK   " if ok else "  FAIL ") + name, os.path.getsize(png) if ok else r.stderr[:200])
    return ok


def run(md_path, sku):
    bl = blocks_with_context(md_path)
    print(f"{os.path.basename(md_path)}: {len(bl)} 张图")
    made = []
    for idx, (heading, block) in enumerate(bl, 1):
        name = f"SKU{sku}-fig{idx:02d}_{slug(heading)}"
        try:
            xml = mm2dio.convert(block, heading)
        except Exception as e:
            print("  PARSE FAIL", name, e)
            continue
        print(f"  [{idx:02d}] {heading[:28]} -> {name}")
        if export(name, xml):
            made.append((idx, name))
    return made


if __name__ == "__main__":
    for p in sorted(glob.glob(os.path.join(BASE, "SKU*.md"))):
        m = re.search(r'SKU(\d)', os.path.basename(p))
        run(p, m.group(1))
