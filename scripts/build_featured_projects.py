"""Generate ONLY the Featured Projects section (no network, RSS, hero or arcade).
Run from any directory: python scripts/build_featured_projects.py [--check]
"""
from __future__ import annotations
import argparse
import json
from pathlib import Path
from html import escape
import re
import xml.etree.ElementTree as ET
try:
    from .graphics import project_card
    from .contractgraph_visual import graph_svg
    from .featured_project_visuals import VISUAL_FILENAMES, project_visual
except ImportError:
    from graphics import project_card
    from contractgraph_visual import graph_svg
    from featured_project_visuals import VISUAL_FILENAMES, project_visual

ROOT = Path(__file__).resolve().parents[1]
START = "<!-- ==================== SECTION 03: FLAGSHIP PROJECTS ==================== -->"
END = "<!-- ==================== SECTION 04: CURRENTLY BUILDING ==================== -->"


def project_rows(projects):
    rows=[]
    for p in projects:
        slug = p["slug"]
        url, name = escape(p["url"],quote=True), escape(p["name"],quote=True)
        rows.append(
            f'<p align="center">\n'
            f'  <a href="{url}">\n'
            f'    <picture>\n'
            f'      <source media="(prefers-color-scheme: dark)" srcset="./assets/projects/{slug}.svg">\n'
            f'      <source media="(prefers-color-scheme: light)" srcset="./assets/projects/{slug}-light.svg">\n'
            f'      <img src="./assets/projects/{slug}.svg" alt="{name}" width="100%" />\n'
            f'    </picture>\n'
            f'  </a>\n'
            f'</p>\n'
        )
    return "".join(rows)+"\n"


def expected_files(root=ROOT):
    projects=json.loads((root/"content/projects.json").read_text())["flagship"]
    settings=json.loads((root/"design/themes.json").read_text())
    theme=settings["presets"][settings["active"]]
    files={}
    for i,p in enumerate(projects,1):
        slug=p["slug"]
        assert p["number"] == f"{i:02}", f"Mismatched number for {slug}"
        for light in (False,True):
            suffix="-light" if light else ""
            card=project_card(p,theme,i,is_light=light)
            for sub in ("","featured/"):
                files[f"assets/projects/{sub}{slug}{suffix}.svg"]=card
            if slug in VISUAL_FILENAMES:
                files[f"assets/projects/visuals/{VISUAL_FILENAMES[slug]}{suffix}.svg"]=project_visual(slug,theme,is_light=light)
            elif slug=="contractgraph":
                files[f"assets/projects/visuals/contractgraph-dag{suffix}.svg"]=graph_svg(theme,is_light=light)
    readme=(root/"README.md").read_text()
    assert readme.count(START)==readme.count(END)==1, "Unexpected section markers; stop."
    prefix,rest=readme.split(START,1)
    section,tail=rest.split(END,1)
    # Retain Section 03 headings verbatim; only replace linked project rows.
    marker='\n<p align="center">\n  <a href="'
    pos=section.find(marker)
    if pos<0:
        raise ValueError("Featured rows not found; do not overwrite README.")
    heading=section[:pos+1]
    rows=section[pos+1:]
    if not re.fullmatch(r'(?s)(<p align="center">\n  <a href="[^"]+">\n    <picture>.*?</picture>\n  </a>\n</p>\n)+\n',rows):
        raise ValueError("Unexpected content in existing project rows; manual merge required.")
    files["README.md"]=prefix+START+heading+project_rows(projects)+END+tail
    return files


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check",action="store_true")
    args=parser.parse_args()
    files=expected_files()
    mismatches=[]
    for rel,content in files.items():
        if rel.endswith(".svg"):
            ET.fromstring(content)
        path=ROOT/rel
        if args.check:
            if not path.is_file() or path.read_text()!=content: mismatches.append(rel)
        else:
            path.parent.mkdir(parents=True,exist_ok=True)
            if not path.is_file() or path.read_text()!=content:
                path.write_text(content,encoding="utf-8")
    if mismatches:
        raise SystemExit("Out of date:\n"+"\n".join(mismatches))
    print(f"{'Verified' if args.check else 'Generated'} {len(files)-1} SVG outputs and scoped README section.")


if __name__=="__main__":
    main()
